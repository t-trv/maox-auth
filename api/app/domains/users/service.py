"""Tài khoản của một app: tạo, sửa, khoá, xoá cứng, nhận lời mời. Không commit: router commit."""

from uuid import UUID

from psycopg import Connection

from ...core.db import set_fields
from ...core.exceptions import Conflict, Invalid, NotFound
from ..events.service import audit

COLS = "id, email, name, status, is_superuser, must_change_password, last_login_at, created_at"


def list_users(db: Connection, app_id) -> list[dict]:
    """Kèm `roles`: mã vai trò gán TOÀN ỨNG DỤNG (không tính vai trò gán trên từng tài nguyên)."""
    return db.execute(f"""SELECT {COLS}, coalesce((SELECT array_agg(r.code) FROM role_assignments ra JOIN roles r ON r.id = ra.role_id
                                                  WHERE ra.user_id = users.id AND ra.entity_id IS NULL), '{{}}') AS roles
                          FROM users WHERE app_id = %s ORDER BY created_at""", (app_id,)).fetchall()


def list_user_roles(db: Connection, app_id, user_id: UUID) -> list[dict]:
    """Mọi vai trò đã gán cho người này: toàn ứng dụng trước, rồi theo từng nút. Vai trò hết hạn vẫn hiện, đánh dấu `expired`."""
    get_user(db, app_id, user_id)
    return db.execute("""SELECT ra.id, r.code AS role_code, r.name AS role_name, ra.entity_id, e.name AS entity_name,
                                t.code AS entity_type, ra.expires_at, coalesce(ra.expires_at <= now(), false) AS expired
                         FROM role_assignments ra JOIN roles r ON r.id = ra.role_id
                         LEFT JOIN entities e ON e.id = ra.entity_id LEFT JOIN resource_types t ON t.id = e.type_id
                         WHERE ra.app_id = %s AND ra.user_id = %s
                         ORDER BY (ra.entity_id IS NOT NULL), e.name, r.level DESC""", (app_id, user_id)).fetchall()


def set_app_role(db: Connection, actor, app_id, user_id: UUID, role_code: str | None, expires_at=None) -> None:
    """Đặt vai trò toàn ứng dụng của người dùng (thay vai trò cũ); role_code rỗng = bỏ vai trò."""
    get_user(db, app_id, user_id)
    role = None
    if role_code:
        role = db.execute("SELECT id FROM roles WHERE app_id = %s AND code = %s", (app_id, role_code)).fetchone()
        if not role:
            raise Invalid("ROLE_UNKNOWN", "Vai trò không tồn tại")
    db.execute("DELETE FROM role_assignments WHERE app_id = %s AND user_id = %s AND entity_id IS NULL", (app_id, user_id))
    if role:
        db.execute("INSERT INTO role_assignments (app_id, user_id, role_id, expires_at) VALUES (%s, %s, %s, %s)",
                   (app_id, user_id, role["id"], expires_at))
    audit(db, app_id, actor, "user.role", "user", user_id,
          after={"app_role": role_code, **({"expires_at": expires_at.isoformat()} if expires_at else {})})


def get_user(db: Connection, app_id, user_id: UUID) -> dict:
    u = db.execute(f"SELECT {COLS} FROM users WHERE app_id = %s AND id = %s", (app_id, user_id)).fetchone()
    if not u:
        raise NotFound("USER_NOT_FOUND", "Không tìm thấy người dùng")
    return u


def create_user(db: Connection, app_id, *, email: str, name: str, password: str,
                must_change_password: bool = False) -> dict:
    if db.execute("SELECT 1 FROM users WHERE app_id = %s AND lower(email) = lower(%s)", (app_id, email)).fetchone():
        raise Conflict("EMAIL_TAKEN", "Email đã được đăng ký trong ứng dụng này")
    return db.execute(f"""INSERT INTO users (app_id, email, name, password_hash, must_change_password)
                          VALUES (%s, %s, %s, crypt(%s, gen_salt('bf')), %s) RETURNING {COLS}""",
                      (app_id, email, name, password, must_change_password)).fetchone()


def update_user(db: Connection, actor, app_id, user_id: UUID, ch: dict) -> dict:
    before = get_user(db, app_id, user_id)
    password = ch.pop("password", None)
    if password:
        db.execute("UPDATE users SET password_hash = crypt(%s, gen_salt('bf')) WHERE id = %s", (password, user_id))
        ch.setdefault("must_change_password", True)
    set_fields(db, "users", user_id, ch)
    if "is_superuser" in ch and ch["is_superuser"] != before["is_superuser"]:  # quyền cao nhất: ghi nhật ký riêng cho dễ tra
        audit(db, app_id, actor, "user.superuser", "user", user_id, before={"is_superuser": before["is_superuser"]},
              after={"is_superuser": ch["is_superuser"], "email": before["email"]})
    if ch.get("status") == "locked" or password:  # khoá / đặt lại mật khẩu: đăng xuất mọi nơi
        db.execute("UPDATE user_sessions SET revoked_at = now() WHERE user_id = %s AND revoked_at IS NULL", (user_id,))
    audit(db, app_id, actor, "user.update", "user", user_id, after={**ch, **({"password": "reset"} if password else {})})
    return get_user(db, app_id, user_id)


def delete_user(db: Connection, actor, app_id, user_id: UUID) -> None:
    """Xoá cứng (app dịch vụ gọi khi chính nó xoá cứng): mất tài khoản, phiên, vai trò; không khôi phục được."""
    u = get_user(db, app_id, user_id)
    db.execute("DELETE FROM users WHERE id = %s", (user_id,))
    audit(db, app_id, actor, "user.delete", "user", None, before={"id": str(user_id), "email": u["email"]})


def claim_invitations(db: Connection, app_id, user_id, email: str) -> None:
    """Lời mời còn hạn gửi tới email này -> vai trò thật trên tài nguyên, rồi xoá lời mời."""
    db.execute(
        """WITH got AS (DELETE FROM invitations WHERE app_id = %(a)s AND lower(email) = lower(%(e)s) RETURNING entity_id, role_id, expires_at)
           INSERT INTO role_assignments (app_id, user_id, role_id, entity_id)
           SELECT %(a)s, %(u)s, role_id, entity_id FROM got WHERE expires_at > now() ON CONFLICT DO NOTHING""",
        {"a": app_id, "u": user_id, "e": email})
