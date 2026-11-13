"""Dữ liệu cho màn "trình quản lý tài nguyên": cây người dùng xem được kèm quyền, và danh sách ai có quyền (kể cả kế thừa)."""

from uuid import UUID

from psycopg import Connection

from ..entities.service import get_entity
from ..rbac import service as rbac
from ..users.service import get_user
from . import engine
from .schemas import AccessOut, EntityCaps, VisibleEntityOut, VisibleIn, VisibleOut


def _ids(db: Connection, user_id, perm: str, ctx: dict, type_code: str | None = None) -> set[UUID]:
    return set(engine.list_accessible(db, user_id, perm, type_code, ctx))


def visible_entities(db: Connection, app_id, body: VisibleIn) -> VisibleOut:
    """Mọi nút người dùng có `<loại>:view`, kèm cờ sửa/xoá/mời và các loại tạo được bên trong: ít truy vấn, không gọi từng nút."""
    get_user(db, app_id, body.user_id)
    ctx = engine.make_ctx(body.context.ip if body.context else None, body.context.time if body.context else None)
    types = [t for t in rbac.list_types(db, app_id) if t["code"] != "user"]
    view: set[UUID] = set()
    update: set[UUID] = set()
    delete: set[UUID] = set()
    for t in types:
        view |= _ids(db, body.user_id, f"{t['code']}:view", ctx, t["code"])
        update |= _ids(db, body.user_id, f"{t['code']}:update", ctx, t["code"])
        delete |= _ids(db, body.user_id, f"{t['code']}:delete", ctx, t["code"])
    invite = _ids(db, body.user_id, "user:invite", ctx)
    live = [t for t in types if not t["archived_at"]]
    create = {t["code"]: _ids(db, body.user_id, f"{t['code']}:create", ctx) for t in live}
    rows = db.execute(
        """SELECT e.id, t.code AS type, e.name, e.parent_id, e.attrs, e.created_at, e.owner_user_id,
                  (SELECT coalesce(u.email, u.username) FROM users u WHERE u.id = e.owner_user_id) AS owner
           FROM entities e JOIN resource_types t ON t.id = e.type_id
           WHERE e.app_id = %s AND e.id = ANY(%s::uuid[]) ORDER BY e.created_at""", (app_id, list(view))).fetchall()
    containers = {t["code"] for t in types if t["is_container"]}
    items = []
    for r in rows:
        creatable = [t["code"] for t in live
                     if r["type"] in containers and r["id"] in create[t["code"]]
                     and (not t["allowed_parent_types"] or r["type"] in t["allowed_parent_types"])]
        items.append(VisibleEntityOut(**r, caps=EntityCaps(update=r["id"] in update, delete=r["id"] in delete, invite=r["id"] in invite),
                                      creatable=creatable))
    roots = [t["code"] for t in live if t["is_container"] and not t["allowed_parent_types"]
             and engine.check(db, body.user_id, f"{t['code']}:create", None, ctx)]
    return VisibleOut(items=items, root_types=roots)


ACCESS_SQL = """
    SELECT ra.id, 'member' AS kind, ra.user_id, coalesce(u.email, u.username) AS who, r.code AS role_code, r.name AS role_name,
           ra.expires_at, coalesce(s.depth > 0, true) AS inherited, ra.entity_id AS source_id, a.name AS source_name,
           (a.owner_user_id IS NOT NULL AND a.owner_user_id = ra.user_id) AS is_owner, coalesce(s.depth, 1000) AS depth
    FROM role_assignments ra
    JOIN users u ON u.id = ra.user_id JOIN roles r ON r.id = ra.role_id
    LEFT JOIN entity_scope(%(e)s) s ON s.entity_id = ra.entity_id
    LEFT JOIN entities a ON a.id = ra.entity_id
    WHERE ra.app_id = %(a)s AND (ra.expires_at IS NULL OR ra.expires_at > now())
      AND (s.entity_id IS NOT NULL OR ra.entity_id IS NULL)
    UNION ALL
    SELECT i.id, 'invitation', NULL, i.email, r.code, r.name, i.expires_at, false, i.entity_id, NULL, false, 0
    FROM invitations i JOIN roles r ON r.id = i.role_id
    WHERE i.app_id = %(a)s AND i.entity_id = %(e)s AND i.expires_at > now()
    ORDER BY depth, is_owner DESC, who"""


def list_access(db: Connection, app_id, entity_id: UUID) -> list[AccessOut]:
    """Gán trực tiếp + kế thừa từ tổ tiên (dừng ở nút inherit=false) + gán toàn ứng dụng + lời mời đang chờ. Gần nhất trước."""
    get_entity(db, app_id, entity_id)
    return [AccessOut(**{k: v for k, v in r.items() if k != "depth"}) for r in db.execute(ACCESS_SQL, {"a": app_id, "e": entity_id}).fetchall()]
