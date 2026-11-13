"""API cho APP SERVICE (API key của app). Service là "người có toàn quyền" trong app của nó nhưng chỉ đụng được dữ liệu
của đúng app sở hữu key."""

from uuid import UUID

from psycopg import Connection

from ...core.exceptions import NotFound
from ..access import engine
from ..access.schemas import AccessibleIn, BatchIn, CheckIn, Context
from ..entities import service as entities
from ..entities.schemas import EntityPatch
from ..users.service import get_user
from .schemas import ServiceEntityIn, SessionCheckIn


def _ctx(ctx: Context | None) -> dict:
    return engine.make_ctx(ctx.ip if ctx else None, ctx.time if ctx else None)


def _own_entities(db: Connection, app_id, ids: list[UUID]) -> set[UUID]:
    if not ids:
        return set()
    return {r["id"] for r in db.execute("SELECT id FROM entities WHERE app_id = %s AND id = ANY(%s::uuid[])", (app_id, ids)).fetchall()}


def check(db: Connection, app_id, body: CheckIn) -> bool:
    get_user(db, app_id, body.user_id)
    if body.entity_id and not _own_entities(db, app_id, [body.entity_id]):
        raise NotFound("ENTITY_NOT_FOUND", "Không tìm thấy tài nguyên")
    return engine.check(db, body.user_id, body.action, body.entity_id, _ctx(body.context))


def check_batch(db: Connection, app_id, body: BatchIn) -> list[bool]:
    """Kết quả theo đúng thứ tự `checks`; entity không thuộc app -> false (không lỗi cả lô)."""
    get_user(db, app_id, body.user_id)
    own = _own_entities(db, app_id, [x.entity_id for x in body.checks if x.entity_id])
    ctx = _ctx(body.context)
    return [(x.entity_id is None or x.entity_id in own) and engine.check(db, body.user_id, x.action, x.entity_id, ctx)
            for x in body.checks]


def list_accessible(db: Connection, app_id, body: AccessibleIn) -> list[UUID]:
    get_user(db, app_id, body.user_id)
    return engine.list_accessible(db, body.user_id, body.action, body.type, _ctx(body.context))


def session_active(db: Connection, app_id, body: SessionCheckIn) -> bool:
    """JWKS không cho biết phiên vừa bị thu hồi / tài khoản vừa bị khoá; service gọi API này cho thao tác nhạy cảm."""
    return db.execute("""SELECT 1 FROM user_sessions s JOIN users u ON u.id = s.user_id
                         WHERE s.id = %s AND s.user_id = %s AND u.app_id = %s AND u.status = 'active'
                           AND s.revoked_at IS NULL AND s.expires_at > now()""",
                      (body.session_id, body.user_id, app_id)).fetchone() is not None


def create_entity(db: Connection, app_id, body: ServiceEntityIn) -> dict:
    if body.owner_user_id:
        get_user(db, app_id, body.owner_user_id)
    return entities.create_entity(db, app_id, None, body.type, body.name, body.parent_id, body.attrs, body.owner_user_id, "service")


def update_entity(db: Connection, app_id, entity_id: UUID, body: EntityPatch, via: dict | None = None) -> dict:
    return entities.update_entity(db, app_id, None, entity_id, body.name, body.attrs, "service", via)


def delete_entity(db: Connection, app_id, entity_id: UUID, via: dict | None = None) -> None:
    entities.delete_entity(db, app_id, None, entity_id, "service", via)
