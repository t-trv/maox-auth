"""Đăng ký, đăng nhập, hồ sơ, đổi mật khẩu. Phiên và token ở sessions.py. Không commit: router commit."""

from psycopg import Connection

from ...core.config import settings
from ...core.exceptions import BadRequest, Forbidden, NotFound, Unauthorized
from ..users import service as users
from . import sessions
from .schemas import LoginIn, SignupIn


def signup(db: Connection, body: SignupIn) -> dict:
    a = db.execute("SELECT id, status FROM apps WHERE code = %s AND deleted_at IS NULL", (body.app_code,)).fetchone()
    if not a:
        raise NotFound("APP_NOT_FOUND", f"Không tìm thấy ứng dụng '{body.app_code}'")
    if a["status"] != "active":
        raise Forbidden("APP_PAUSED", "Ứng dụng đang tạm dừng")
    u = users.create_user(db, a["id"], email=body.email, username=None, name=body.name, password=body.password)
    tenant_id = None
    if body.app_code == settings.core_app_code:  # đăng ký Core = tạo tenant + tenant_owner
        tenant_id = db.execute(
            """INSERT INTO entities (app_id, type_id, name, owner_user_id)
               SELECT %s, id, %s, %s FROM resource_types WHERE app_id = %s AND code = 'tenant' RETURNING id""",
            (a["id"], body.org or body.name or body.email, u["id"], a["id"])).fetchone()["id"]
        db.execute("""INSERT INTO role_assignments (app_id, user_id, role_id, entity_id)
                      SELECT %s, %s, id, %s FROM roles WHERE app_id = %s AND code = 'tenant_owner'""",
                   (a["id"], u["id"], tenant_id, a["id"]))
    else:
        users.claim_invitations(db, a["id"], u["id"], body.email)
    return {"user_id": u["id"], "tenant_entity_id": tenant_id}


def login(db: Connection, body: LoginIn) -> dict:
    ident = body.login.strip().lower()
    u = db.execute(
        f"""SELECT u.id, u.app_id, u.email, u.username, u.status, u.must_change_password, a.status AS app_status, a.access_ttl_minutes
            FROM users u JOIN apps a ON a.id = u.app_id
            WHERE a.code = %s AND a.deleted_at IS NULL
              AND {"lower(u.email)" if "@" in ident else "u.username"} = %s
              AND u.password_hash = crypt(%s, u.password_hash)""", (body.app_code, ident, body.password)).fetchone()
    if not u:  # lỗi chung: không lộ tài khoản có tồn tại hay không
        raise Unauthorized("LOGIN_FAILED", "Sai mã ứng dụng, tài khoản hoặc mật khẩu")
    if u["app_status"] != "active":
        raise Forbidden("APP_PAUSED", "Ứng dụng đang tạm dừng")
    if u["status"] != "active":
        raise Forbidden("ACCOUNT_LOCKED", "Tài khoản đã bị khoá")
    db.execute("UPDATE users SET last_login_at = now() WHERE id = %s", (u["id"],))
    if u["email"] and body.app_code != settings.core_app_code:
        users.claim_invitations(db, u["app_id"], u["id"], u["email"])
    sid, refresh = sessions.start_session(db, u["id"])
    return sessions.token_pair(u, body.app_code, sid, refresh, u["must_change_password"])


def refresh(db: Connection, rt: str):
    """Trả (TokenOut dict | None, lỗi | None); router commit trước khi raise lỗi (thu hồi phiên bị dùng lại phải được lưu)."""
    s, new, fail = sessions.rotate(db, rt)
    if fail:
        return None, fail
    return sessions.token_pair({**s, "id": s["user_id"]}, s["app_code"], str(s["id"]), new), None


def get_me(db: Connection, user_id) -> dict:
    u = db.execute(
        """SELECT u.id, u.email, u.username, u.name, u.status, u.must_change_password, u.created_at, a.code AS app_code
           FROM users u JOIN apps a ON a.id = u.app_id WHERE u.id = %s""", (user_id,)).fetchone()
    if u["app_code"] == settings.core_app_code:
        u["tenants"] = db.execute(
            """SELECT e.id, e.name FROM role_assignments ra JOIN roles r ON r.id = ra.role_id AND r.code = 'tenant_owner'
               JOIN entities e ON e.id = ra.entity_id WHERE ra.user_id = %s ORDER BY e.created_at""", (u["id"],)).fetchall()
    return u


def change_password(db: Connection, claims: dict, old: str, new: str) -> None:
    """Đổi mật khẩu, gỡ cờ must_change_password, thu hồi MỌI phiên khác (giữ phiên hiện tại)."""
    ok = db.execute(
        """UPDATE users SET password_hash = crypt(%s, gen_salt('bf')), must_change_password = false
           WHERE id = %s AND password_hash = crypt(%s, password_hash) RETURNING id""", (new, claims["sub"], old)).fetchone()
    if not ok:
        raise BadRequest("PASSWORD_WRONG", "Mật khẩu hiện tại không đúng")
    db.execute("UPDATE user_sessions SET revoked_at = now() WHERE user_id = %s AND id <> %s AND revoked_at IS NULL",
               (claims["sub"], claims["sid"]))
