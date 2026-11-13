"""Mọi endpoint của app service, dưới /service (xác thực bằng API key)."""

from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends

from ...core.auth import require_app_key
from ...core.db import Db
from ...core.exceptions import Gone, NotFound
from ..access import explorer
from ..access.schemas import AccessibleIn, AccessibleOut, AccessOut, BatchIn, BatchOut, CheckIn, CheckOut, VisibleIn, VisibleOut
from ..entities import service as entities
from ..entities.schemas import EntityOut, EntityPatch
from ..manifest import service as manifest
from ..manifest.schemas import ManifestIn, ManifestOut
from ..members import service as members
from ..members.schemas import MemberAddedOut, MemberIn, MemberOut, MemberPatch
from ..rbac import service as rbac
from ..rbac.schemas import RoleOut, TypeOut
from ..users import service as users
from ..users.schemas import UserIn, UserOut, UserPatch
from ..webhooks import service as webhooks
from ..webhooks.schemas import EventOut, WebhookIn, WebhookOut
from ..events.service import actor_service, list_events
from . import service
from .schemas import ServiceEntityIn, SessionActiveOut, SessionCheckIn, WhoamiOut

router = APIRouter(prefix="/api/v1/service")
Key = Annotated[dict, Depends(require_app_key)]


@router.get("/whoami", response_model=WhoamiOut)
def whoami(key: Key):
    return {"app_code": key["code"], "key_id": key["key_id"]}


# --- kiểm quyền ---------------------------------------------------------------------------------
@router.post("/check", response_model=CheckOut)
def check(body: CheckIn, key: Key, db: Db):
    return {"allowed": service.check(db, key["id"], body)}


@router.post("/check/batch", response_model=BatchOut)
def check_batch(body: BatchIn, key: Key, db: Db):
    return {"results": service.check_batch(db, key["id"], body)}


@router.post("/accessible", response_model=AccessibleOut)
def accessible(body: AccessibleIn, key: Key, db: Db):
    return {"entity_ids": service.list_accessible(db, key["id"], body)}


@router.post("/sessions/check", response_model=SessionActiveOut)
def session_check(body: SessionCheckIn, key: Key, db: Db):
    return {"active": service.session_active(db, key["id"], body)}


# --- danh mục: manifest + đọc loại / vai trò -------------------------------------------------------
@router.put("/manifest", response_model=ManifestOut)
def put_manifest(body: ManifestIn, key: Key, db: Db):
    """App service nộp loại tài nguyên, quyền, vai trò của mình (idempotent)."""
    out = manifest.apply(db, key["id"], body)
    db.commit()
    return out


@router.get("/types", response_model=list[TypeOut])
def list_types(key: Key, db: Db):
    return rbac.list_types(db, key["id"])


@router.get("/roles", response_model=list[RoleOut])
def list_roles(key: Key, db: Db):
    return rbac.list_roles(db, key["id"])


# --- tài nguyên + thành viên ----------------------------------------------------------------------
@router.post("/entities", status_code=201, response_model=EntityOut)
def create_entity(body: ServiceEntityIn, key: Key, db: Db):
    out = service.create_entity(db, key["id"], body)
    db.commit()
    return out


@router.post("/entities/visible", response_model=VisibleOut)
def visible_entities(body: VisibleIn, key: Key, db: Db):
    """Cây tài nguyên người dùng xem được, kèm cờ quyền: dữ liệu cho màn trình quản lý."""
    return explorer.visible_entities(db, key["id"], body)


@router.get("/entities/{entity_id}", response_model=EntityOut)
def get_entity(entity_id: UUID, key: Key, db: Db):
    return entities.get_entity(db, key["id"], entity_id)


@router.patch("/entities/{entity_id}", response_model=EntityOut)
def update_entity(entity_id: UUID, body: EntityPatch, key: Key, db: Db):
    out = service.update_entity(db, key["id"], entity_id, body, actor_service(key["key_id"]))
    db.commit()
    return out


@router.delete("/entities/{entity_id}", status_code=204)
def delete_entity(entity_id: UUID, key: Key, db: Db):
    service.delete_entity(db, key["id"], entity_id, actor_service(key["key_id"]))
    db.commit()


@router.get("/entities/{entity_id}/members", response_model=list[MemberOut])
def list_members(entity_id: UUID, key: Key, db: Db):
    return members.list_members(db, key["id"], entity_id)


@router.post("/entities/{entity_id}/members", status_code=201, response_model=MemberAddedOut)
def add_member(entity_id: UUID, body: MemberIn, key: Key, db: Db):
    out = members.add_member(db, key["id"], entity_id, body)
    db.commit()
    return out


@router.get("/entities/{entity_id}/access", response_model=list[AccessOut])
def list_access(entity_id: UUID, key: Key, db: Db):
    """Ai có quyền trên tài nguyên: gán trực tiếp, kế thừa từ tổ tiên, lời mời đang chờ."""
    return explorer.list_access(db, key["id"], entity_id)


@router.patch("/entities/{entity_id}/members/{member_id}", status_code=204)
def change_member_role(entity_id: UUID, member_id: UUID, body: MemberPatch, key: Key, db: Db):
    members.change_role(db, key["id"], entity_id, member_id, body)
    db.commit()


@router.delete("/entities/{entity_id}/members/{member_id}", status_code=204)
def remove_member(entity_id: UUID, member_id: UUID, key: Key, db: Db):
    members.remove_member(db, key["id"], entity_id, member_id)
    db.commit()


# --- tài khoản ------------------------------------------------------------------------------------
@router.post("/users", status_code=201, response_model=UserOut)
def create_user(body: UserIn, key: Key, db: Db):
    out = users.create_user(db, key["id"], **body.model_dump())
    db.commit()
    return out


@router.get("/users/{user_id}", response_model=UserOut)
def get_user(user_id: UUID, key: Key, db: Db):
    """Người đã xoá mềm vẫn trả 200 (status = deleted); đã xoá vĩnh viễn trả 410."""
    try:
        return users.get_user(db, key["id"], user_id)
    except NotFound:
        if users.tombstone(db, key["id"], user_id):
            raise Gone("USER_PURGED", "Tài khoản đã bị xoá vĩnh viễn")
        raise


@router.patch("/users/{user_id}", response_model=UserOut)
def update_user(user_id: UUID, body: UserPatch, key: Key, db: Db):
    out = users.update_user(db, None, key["id"], user_id, body.model_dump(exclude_none=True), actor_service(key["key_id"]))
    db.commit()
    return out


@router.delete("/users/{user_id}", status_code=204)
def delete_user(user_id: UUID, key: Key, db: Db):
    users.delete_user(db, None, key["id"], user_id, actor_service(key["key_id"]))
    db.commit()


# --- webhook và luồng sự kiện ---------------------------------------------------------------------
@router.get("/webhook", response_model=WebhookOut)
def get_webhook(key: Key, db: Db):
    return webhooks.get_config(db, key["id"])


@router.put("/webhook", response_model=WebhookOut)
def set_webhook(body: WebhookIn, key: Key, db: Db):
    """Đăng ký địa chỉ nhận sự kiện. Lần đầu trả `secret` (chỉ một lần) để ký HMAC."""
    out = webhooks.set_config(db, key["id"], body.url, body.events)
    db.commit()
    return out


@router.post("/webhook/secret", response_model=WebhookOut)
def rotate_webhook_secret(key: Key, db: Db):
    out = webhooks.rotate_secret(db, key["id"])
    db.commit()
    return out


@router.delete("/webhook", status_code=204)
def clear_webhook(key: Key, db: Db):
    webhooks.clear_config(db, key["id"])
    db.commit()


@router.get("/events", response_model=list[EventOut])
def events(key: Key, db: Db, after: str | None = None, limit: int = 100, type: str | None = None):
    """Sự kiện của app theo thứ tự tăng dần, để bắt kịp khi lỡ webhook: truyền `after` = id sự kiện xử lý cuối."""
    return list_events(db, key["id"], key["code"], after, limit, type)
