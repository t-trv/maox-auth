"""Lời mời đăng ký (app_invitations): email được phép tạo tài khoản ở app chế độ `invite` và nhận vai trò toàn app.
Lời mời được nhận ở bước xác minh email (auth/service.py). Không commit: router commit."""

from uuid import UUID

from psycopg import Connection

from ...core.config import settings
from ...core.exceptions import Conflict, Invalid, NotFound
from ..events.service import audit


def list_invites(db: Connection, app_id) -> list[dict]:
    """Chỉ lời mời còn hạn."""
    return db.execute("""SELECT i.id, i.email, r.code AS role, i.expires_at, i.created_at
                         FROM app_invitations i JOIN roles r ON r.id = i.role_id
                         WHERE i.app_id = %s AND i.expires_at > now() ORDER BY i.created_at DESC""", (app_id,)).fetchall()


def create_invite(db: Connection, actor, app_id, email: str, role_code: str) -> dict:
    """Mời lại cùng email thì làm mới hạn và đổi vai trò."""
    role = db.execute("SELECT id FROM roles WHERE app_id = %s AND code = %s", (app_id, role_code)).fetchone()
    if not role:
        raise Invalid("ROLE_UNKNOWN", "Vai trò không tồn tại")
    if db.execute("SELECT 1 FROM users WHERE app_id = %s AND lower(email) = lower(%s)", (app_id, email)).fetchone():
        raise Conflict("EMAIL_TAKEN", "Email này đã có tài khoản trong ứng dụng")
    row = db.execute(
        """INSERT INTO app_invitations (app_id, email, role_id, expires_at) VALUES (%s, lower(%s), %s, now() + make_interval(days => %s))
           ON CONFLICT (app_id, lower(email)) DO UPDATE SET role_id = EXCLUDED.role_id, expires_at = EXCLUDED.expires_at, created_at = now()
           RETURNING id""", (app_id, email, role["id"], settings.invite_ttl_days)).fetchone()
    audit(db, app_id, actor, "app_invite.create", "app_invitation", row["id"], after={"email": email.lower(), "role": role_code})
    return next(i for i in list_invites(db, app_id) if i["id"] == row["id"])


def delete_invite(db: Connection, actor, app_id, invite_id: UUID) -> None:
    if not db.execute("DELETE FROM app_invitations WHERE id = %s AND app_id = %s RETURNING id", (invite_id, app_id)).fetchone():
        raise NotFound("INVITE_NOT_FOUND", "Không tìm thấy lời mời")
    audit(db, app_id, actor, "app_invite.delete", "app_invitation", invite_id)
