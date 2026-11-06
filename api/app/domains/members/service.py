"""Thành viên / lời mời trên một tài nguyên. Do app service gọi (đã tự kiểm quyền người dùng). Không commit: router commit."""

from uuid import UUID

from psycopg import Connection

from ...core.exceptions import Invalid, NotFound
from ..entities.service import get_entity
from ..events.service import audit
from .schemas import MemberIn


def list_members(db: Connection, app_id, entity_id: UUID) -> list[dict]:
    get_entity(db, app_id, entity_id)
    return db.execute(
        """SELECT ra.id, 'member' AS kind, coalesce(u.email, u.username) AS who, r.code AS role_code, ra.expires_at
           FROM role_assignments ra JOIN users u ON u.id = ra.user_id JOIN roles r ON r.id = ra.role_id
           WHERE ra.app_id = %(a)s AND ra.entity_id = %(e)s
           UNION ALL
           SELECT i.id, 'invitation', i.email, r.code, i.expires_at FROM invitations i JOIN roles r ON r.id = i.role_id
           WHERE i.app_id = %(a)s AND i.entity_id = %(e)s AND i.expires_at > now()""",
        {"a": app_id, "e": entity_id}).fetchall()


def add_member(db: Connection, app_id, entity_id: UUID, body: MemberIn) -> dict:
    """Email đã có tài khoản -> gán vai trò ngay; chưa có -> lời mời, nhận khi họ đăng ký/đăng nhập."""
    get_entity(db, app_id, entity_id)
    role = db.execute("SELECT id FROM roles WHERE app_id = %s AND code = %s", (app_id, body.role_code)).fetchone()
    if not role:
        raise Invalid("ROLE_UNKNOWN", "Vai trò không tồn tại")
    user = db.execute("SELECT id FROM users WHERE app_id = %s AND lower(email) = lower(%s)", (app_id, body.email)).fetchone()
    if user:
        db.execute("""INSERT INTO role_assignments (app_id, user_id, role_id, entity_id) VALUES (%s, %s, %s, %s)
                      ON CONFLICT DO NOTHING""", (app_id, user["id"], role["id"], entity_id))
    else:
        db.execute("""INSERT INTO invitations (app_id, entity_id, email, role_id, expires_at)
                      VALUES (%s, %s, %s, %s, now() + interval '14 days') ON CONFLICT DO NOTHING""",
                   (app_id, entity_id, body.email, role["id"]))
    audit(db, app_id, None, "member.add", "entity", entity_id, after={"email": body.email, "role": body.role_code})
    return {"kind": "member" if user else "invitation"}


def remove_member(db: Connection, app_id, entity_id: UUID, member_id: UUID) -> None:
    removed = any(db.execute(f"DELETE FROM {t} WHERE id = %s AND app_id = %s AND entity_id = %s RETURNING id",
                             (member_id, app_id, entity_id)).fetchone() for t in ("role_assignments", "invitations"))
    if not removed:
        raise NotFound("MEMBER_NOT_FOUND", "Không tìm thấy thành viên")
    audit(db, app_id, None, "member.remove", "entity", entity_id, before={"id": str(member_id)})
