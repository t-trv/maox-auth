"""Đăng ký, đăng nhập, hồ sơ, đổi mật khẩu. Phiên và token ở sessions.py. Không commit: router commit."""

import logging
from uuid import uuid4

from psycopg import Connection

from ...core import ratelimit, storage
from ...core.config import settings
from ...core.exceptions import BadRequest, Forbidden, NotFound, Unauthorized
from ..users import service as users
from . import otp, sessions
from .schemas import LoginIn, SignupIn

log = logging.getLogger(__name__)


def _too_many() -> ratelimit.TooMany:
    return ratelimit.TooMany("TOO_MANY_REQUESTS", "Quá nhiều yêu cầu từ địa chỉ này. Vui lòng thử lại sau.")


def signup(db: Connection, body: SignupIn, ip: str, trusted: bool) -> tuple[dict, str | None]:
    """Trả (kết quả, mã OTP cần gửi tới email). Tài khoản chưa đăng nhập được cho tới khi xác minh email.
    Giới hạn theo IP chỉ áp khi `trusted` (backend app gửi IP thật); chế độ đăng ký theo app: public / invite / closed."""
    if body.password != body.password_confirm:
        raise BadRequest("PASSWORD_MISMATCH", "Mật khẩu nhập lại không khớp")
    a = db.execute("SELECT id, status, signup_mode FROM apps WHERE code = %s", (body.app_code,)).fetchone()
    if not a:
        raise NotFound("APP_NOT_FOUND", f"Không tìm thấy ứng dụng '{body.app_code}'")
    if a["status"] != "active":
        raise Forbidden("APP_PAUSED", "Ứng dụng đang tạm dừng")
    if trusted:
        key = f"{body.app_code}|{ip}"
        if settings.ip_max_per_hour and ratelimit.count(db, "signup", key) >= settings.ip_max_per_hour:
            raise _too_many()
        ratelimit.hit("signup", key)
    if a["signup_mode"] == "closed":
        raise Forbidden("SIGNUP_CLOSED", "Bạn không được phép đăng ký")
    if a["signup_mode"] == "invite" and not db.execute(
            "SELECT 1 FROM app_invitations WHERE app_id = %s AND lower(email) = lower(%s) AND expires_at > now()",
            (a["id"], body.email)).fetchone():
        raise Forbidden("SIGNUP_NOT_INVITED", "Bạn chưa được phép đăng ký")
    u = users.create_user(db, a["id"], email=body.email, name=body.name.strip(), password=body.password)
    db.execute("UPDATE users SET email_unverified = true WHERE id = %s", (u["id"],))
    tenant_id = None
    if body.app_code == settings.core_app_code:  # đăng ký Core = tạo tenant + tenant_owner
        tenant_id = db.execute(
            """INSERT INTO entities (app_id, type_id, name, owner_user_id)
               SELECT %s, id, %s, %s FROM resource_types WHERE app_id = %s AND code = 'tenant' RETURNING id""",
            (a["id"], body.org or body.name, u["id"], a["id"])).fetchone()["id"]
        db.execute("""INSERT INTO role_assignments (app_id, user_id, role_id, entity_id)
                      SELECT %s, %s, id, %s FROM roles WHERE app_id = %s AND code = 'tenant_owner'""",
                   (a["id"], u["id"], tenant_id, a["id"]))
    # lời mời được nhận ở lần đăng nhập đầu (sau khi xác minh email), không nhận ngay lúc đăng ký
    return {"user_id": u["id"], "tenant_entity_id": tenant_id}, otp.issue(db, u["id"], "verify")


def login(db: Connection, body: LoginIn, ip: str) -> dict:
    """Sai mật khẩu quá `login_max_fail_per_hour` lần/giờ trên cùng cặp (email, IP) thì khoá cặp đó, kể cả khi sau đó nhập đúng."""
    ident = body.login.strip().lower()
    fail_key = f"{body.app_code}|{ident}|{ip}"
    if settings.login_max_fail_per_hour and ratelimit.count(db, "login_fail", fail_key) >= settings.login_max_fail_per_hour:
        raise ratelimit.TooMany("TOO_MANY_ATTEMPTS", "Đăng nhập sai quá nhiều lần. Vui lòng thử lại sau 1 giờ.")
    u = db.execute(
        """SELECT u.id, u.app_id, u.email, u.status, u.must_change_password, u.email_unverified, a.status AS app_status, a.access_ttl_minutes
            FROM users u JOIN apps a ON a.id = u.app_id
            WHERE a.code = %s
              AND lower(u.email) = %s
              AND u.password_hash = crypt(%s, u.password_hash)""", (body.app_code, ident, body.password)).fetchone()
    if not u:  # lỗi chung: không lộ tài khoản có tồn tại hay không
        ratelimit.hit("login_fail", fail_key)
        raise Unauthorized("LOGIN_FAILED", "Sai mã ứng dụng, tài khoản hoặc mật khẩu")
    if u["app_status"] != "active":
        raise Forbidden("APP_PAUSED", "Ứng dụng đang tạm dừng")
    if u["status"] != "active":
        raise Forbidden("ACCOUNT_LOCKED", "Tài khoản đã bị khoá")
    if u["email_unverified"]:
        raise Forbidden("EMAIL_NOT_VERIFIED", "Email chưa được xác minh")
    ratelimit.clear(db, "login_fail", fail_key)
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
        """SELECT u.id, u.email, u.name, u.status, u.must_change_password, u.created_at, a.code AS app_code,
                  '/media/' || u.avatar_key AS avatar_url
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


def _find(db: Connection, app_code: str, email: str) -> dict | None:
    return db.execute(
        """SELECT u.id, u.app_id, u.email, u.status, u.email_unverified FROM users u JOIN apps a ON a.id = u.app_id
           WHERE a.code = %s AND lower(u.email) = lower(%s)""", (app_code, email)).fetchone()


def resend_verification(db: Connection, app_code: str, email: str) -> str | None:
    """Mã mới để gửi, hoặc None (không có tài khoản chờ xác minh / đang bị giới hạn). Người gọi luôn trả kết quả giống nhau."""
    u = _find(db, app_code, email)
    return otp.issue(db, u["id"], "verify") if u and u["email_unverified"] and u["status"] == "active" else None


def verify_email(db: Connection, app_code: str, email: str, code: str) -> bool:
    u = _find(db, app_code, email)
    if not (u and u["email_unverified"] and otp.check(db, u["id"], "verify", code)):
        return False
    db.execute("UPDATE users SET email_unverified = false WHERE id = %s", (u["id"],))
    _grant_on_verified(db, u)
    return True


def _grant_on_verified(db: Connection, u: dict) -> None:
    """Email đã được chứng minh: nhận vai trò toàn app từ lời mời còn hạn (và xoá lời mời), nếu không có thì vai trò mặc định của app."""
    inv = db.execute("""DELETE FROM app_invitations WHERE app_id = %s AND lower(email) = lower(%s)
                        RETURNING role_id, expires_at > now() AS valid""", (u["app_id"], u["email"])).fetchone()
    role_id = inv["role_id"] if inv and inv["valid"] else \
        db.execute("SELECT default_role_id FROM apps WHERE id = %s", (u["app_id"],)).fetchone()["default_role_id"]
    if role_id:
        db.execute("INSERT INTO role_assignments (app_id, user_id, role_id) VALUES (%s, %s, %s)", (u["app_id"], u["id"], role_id))


def forgot_password(db: Connection, app_code: str, email: str, ip: str, trusted: bool) -> str | None:
    """Giới hạn theo IP (khi `trusted`) trả None như mọi trường hợp không gửi mã: phản hồi bên ngoài không đổi."""
    if trusted:
        key = f"{app_code}|{ip}"
        if settings.ip_max_per_hour and ratelimit.count(db, "forgot", key) >= settings.ip_max_per_hour:
            return None
        ratelimit.hit("forgot", key)
    u = _find(db, app_code, email)
    return otp.issue(db, u["id"], "reset") if u and u["status"] == "active" else None


def check_reset_code(db: Connection, app_code: str, email: str, code: str) -> bool:
    """Chỉ kiểm tra mã quên mật khẩu (không đánh dấu đã dùng), để web cho nhập mật khẩu mới sau khi mã đúng."""
    u = _find(db, app_code, email)
    return bool(u and u["status"] == "active" and otp.check(db, u["id"], "reset", code, consume=False))


def reset_password(db: Connection, app_code: str, email: str, code: str, new: str) -> bool:
    """Đặt mật khẩu mới bằng OTP, thu hồi mọi phiên. Mã đúng cũng chứng minh email là của người dùng."""
    u = _find(db, app_code, email)
    if not (u and u["status"] == "active" and otp.check(db, u["id"], "reset", code)):
        return False
    db.execute("""UPDATE users SET password_hash = crypt(%s, gen_salt('bf')), must_change_password = false, email_unverified = false
                  WHERE id = %s""", (new, u["id"]))
    if u["email_unverified"]:
        _grant_on_verified(db, u)
    db.execute("UPDATE user_sessions SET revoked_at = now() WHERE user_id = %s AND revoked_at IS NULL", (u["id"],))
    return True


def set_avatar(db: Connection, user_id, data: bytes) -> None:
    """Lưu ảnh đại diện mới (khoá mới mỗi lần nên trình duyệt cache lâu được), rồi xoá ảnh cũ."""
    if len(data) > settings.avatar_max_bytes:
        raise BadRequest("AVATAR_TOO_LARGE", "Ảnh tối đa 1 MB")
    kind = storage.sniff_image(data)
    if not kind:
        raise BadRequest("AVATAR_INVALID", "Chỉ nhận ảnh JPG, PNG hoặc WebP")
    key = f"avatars/{user_id}/{uuid4().hex}{kind[1]}"
    storage.put(key, data, kind[0])
    old = db.execute("SELECT avatar_key FROM users WHERE id = %s", (user_id,)).fetchone()["avatar_key"]
    db.execute("UPDATE users SET avatar_key = %s WHERE id = %s", (key, user_id))
    _drop(old)


def remove_avatar(db: Connection, user_id) -> None:
    old = db.execute("SELECT avatar_key FROM users WHERE id = %s", (user_id,)).fetchone()["avatar_key"]
    db.execute("UPDATE users SET avatar_key = NULL WHERE id = %s", (user_id,))
    _drop(old)


def _drop(key: str | None) -> None:
    """Xoá ảnh cũ; lỗi thì chỉ ghi log (ảnh mồ côi không ảnh hưởng người dùng)."""
    if not key:
        return
    try:
        storage.remove(key)
    except Exception:
        log.warning("Không xoá được ảnh cũ %s", key, exc_info=True)
