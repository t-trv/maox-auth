"""Thành viên / lời mời trên một tài nguyên. Do app service gọi (đã tự kiểm quyền người dùng). Không commit: router commit."""

from uuid import UUID

from psycopg import Connection

from ...core.exceptions import Forbidden, Invalid, NotFound
from ..access import engine
from ..entities.service import get_entity
from ..events.service import audit
from ..users.service import get_user
from .schemas import MemberIn, MemberPatch


def _level_of(db: Connection, user_id, entity_id: UUID) -> int:
    """Cấp bậc cao nhất của người dùng trên nút này: vai trò gán toàn app hoặc ở nút / tổ tiên kế thừa xuống. Superuser = cao nhất."""
    if db.execute("SELECT is_superuser FROM users WHERE id = %s", (user_id,)).fetchone()["is_superuser"]:
        return 10**6
    row = db.execute("""SELECT max(r.level) AS lv FROM role_assignments ra JOIN roles r ON r.id = ra.role_id
                        WHERE ra.user_id = %s AND (ra.expires_at IS NULL OR ra.expires_at > now())
                          AND (ra.entity_id IS NULL OR ra.entity_id IN (SELECT entity_id FROM entity_scope(%s)))""",
                     (user_id, entity_id)).fetchone()
    return row["lv"] if row["lv"] is not None else -1


def _guard(db: Connection, app_id, by_user_id, entity_id: UUID, *roles) -> None:
    """Người thao tác (by_user_id, bắt buộc) phải có `user:invite` trên nút này và cấp bậc CAO HƠN HẲN mọi vai trò liên quan
    (vai trò mới và vai trò hiện tại của người bị đổi / gỡ). Core web (tài khoản cấu hình app) truyền None: không kiểm."""
    if not by_user_id:
        return
    get_user(db, app_id, by_user_id)
    engine.require(db, by_user_id, "user:invite", entity_id)
    mine = _level_of(db, by_user_id, entity_id)
    for r in roles:
        if r["level"] >= mine:
            raise Forbidden("ROLE_ESCALATION", f"Không thể thao tác với vai trò '{r['code']}': cấp {r['level']} không thấp hơn cấp của bạn ({mine})")


def _role(db: Connection, app_id, code: str) -> dict:
    role = db.execute("SELECT id, code, level FROM roles WHERE app_id = %s AND code = %s", (app_id, code)).fetchone()
    if not role:
        raise Invalid("ROLE_UNKNOWN", "Vai trò không tồn tại")
    return role


def _member_role(db: Connection, app_id, entity_id: UUID, member_id: UUID) -> dict:
    """Vai trò hiện tại của một thành viên hoặc lời mời trên nút."""
    for t in ("role_assignments", "invitations"):
        row = db.execute(f"""SELECT r.id, r.code, r.level FROM {t} x JOIN roles r ON r.id = x.role_id
                             WHERE x.id = %s AND x.app_id = %s AND x.entity_id = %s""", (member_id, app_id, entity_id)).fetchone()
        if row:
            return row
    raise NotFound("MEMBER_NOT_FOUND", "Không tìm thấy thành viên")


def list_members(db: Connection, app_id, entity_id: UUID) -> list[dict]:
    get_entity(db, app_id, entity_id)
    return db.execute(
        """SELECT ra.id, 'member' AS kind, u.email AS who, r.code AS role_code, ra.expires_at
           FROM role_assignments ra JOIN users u ON u.id = ra.user_id JOIN roles r ON r.id = ra.role_id
           WHERE ra.app_id = %(a)s AND ra.entity_id = %(e)s
           UNION ALL
           SELECT i.id, 'invitation', i.email, r.code, i.expires_at FROM invitations i JOIN roles r ON r.id = i.role_id
           WHERE i.app_id = %(a)s AND i.entity_id = %(e)s AND i.expires_at > now()""",
        {"a": app_id, "e": entity_id}).fetchall()


def add_member(db: Connection, app_id, entity_id: UUID, body: MemberIn, by_user_id: UUID | None) -> dict:
    """Email đã có tài khoản -> gán vai trò ngay; chưa có -> lời mời, nhận khi họ đăng ký/đăng nhập."""
    get_entity(db, app_id, entity_id)
    role = _role(db, app_id, body.role_code)
    _guard(db, app_id, by_user_id, entity_id, role)
    user = db.execute("SELECT id FROM users WHERE app_id = %s AND lower(email) = lower(%s)", (app_id, body.email)).fetchone()
    if user:
        db.execute("""INSERT INTO role_assignments (app_id, user_id, role_id, entity_id, expires_at) VALUES (%s, %s, %s, %s, %s)
                      ON CONFLICT DO NOTHING""", (app_id, user["id"], role["id"], entity_id, body.expires_at))
    else:
        db.execute("""INSERT INTO invitations (app_id, entity_id, email, role_id, expires_at)
                      VALUES (%s, %s, %s, %s, now() + interval '14 days') ON CONFLICT DO NOTHING""",
                   (app_id, entity_id, body.email, role["id"]))
    audit(db, app_id, None, "member.add", "entity", entity_id,
          after={"email": body.email, "role": body.role_code, **({"expires_at": body.expires_at.isoformat()} if user and body.expires_at else {})})
    return {"kind": "member" if user else "invitation"}


def remove_member(db: Connection, app_id, entity_id: UUID, member_id: UUID, by_user_id: UUID | None) -> None:
    if by_user_id:
        _guard(db, app_id, by_user_id, entity_id, _member_role(db, app_id, entity_id, member_id))
    removed = any(db.execute(f"DELETE FROM {t} WHERE id = %s AND app_id = %s AND entity_id = %s RETURNING id",
                             (member_id, app_id, entity_id)).fetchone() for t in ("role_assignments", "invitations"))
    if not removed:
        raise NotFound("MEMBER_NOT_FOUND", "Không tìm thấy thành viên")
    audit(db, app_id, None, "member.remove", "entity", entity_id, before={"id": str(member_id)})


def change_role(db: Connection, app_id, entity_id: UUID, member_id: UUID, body: MemberPatch, by_user_id: UUID | None) -> None:
    get_entity(db, app_id, entity_id)
    role = _role(db, app_id, body.role_code)
    _guard(db, app_id, by_user_id, entity_id, role, _member_role(db, app_id, entity_id, member_id))
    if "expires_at" in body.model_fields_set:  # chỉ người đã có tài khoản mới có hạn vai trò
        db.execute("UPDATE role_assignments SET expires_at = %s WHERE id = %s AND app_id = %s AND entity_id = %s",
                   (body.expires_at, member_id, app_id, entity_id))
    changed = any(db.execute(f"UPDATE {t} SET role_id = %s WHERE id = %s AND app_id = %s AND entity_id = %s RETURNING id",
                             (role["id"], member_id, app_id, entity_id)).fetchone() for t in ("role_assignments", "invitations"))
    if not changed:
        raise NotFound("MEMBER_NOT_FOUND", "Không tìm thấy thành viên")
    audit(db, app_id, None, "member.role", "entity", entity_id, after={"id": str(member_id), "role": body.role_code})
