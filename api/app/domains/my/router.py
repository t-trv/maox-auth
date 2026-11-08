"""Endpoint cho NGƯỜI DÙNG của một app (access token), dưới /my. App lấy từ token. Dùng cho app khách chạy phía trình duyệt
(như maox-demo): cây tài nguyên, tạo/sửa/xoá, mời người, đổi vai trò. Quyền kiểm bằng cùng engine với /service.
Không có quyền xem -> 404 (không lộ tồn tại); xem được nhưng thiếu quyền thao tác -> 403."""

from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends

from ...core.auth import current_user
from ...core.db import Db
from ...core.exceptions import NotFound
from ..access import engine, explorer
from ..access.schemas import AccessOut, VisibleIn, VisibleOut
from ..entities import service as entities
from ..entities.schemas import EntityIn, EntityOut, EntityPatch
from ..members import service as members
from ..members.schemas import MemberAddedOut, MemberIn, MemberPatch
from ..rbac import service as rbac
from ..rbac.schemas import RoleOut, TypeOut

router = APIRouter(prefix="/api/v1/my")
Me = Annotated[dict, Depends(current_user)]


def _entity(db, me, entity_id: UUID, action: str = "view") -> dict:
    """Entity của app mình; không xem được -> 404; thiếu quyền `<loại>:<action>` -> 403."""
    e = entities.get_entity(db, me["app_id"], entity_id)
    if not engine.check(db, me["sub"], f"{e['type']}:view", entity_id):
        raise NotFound("ENTITY_NOT_FOUND", "Không tìm thấy tài nguyên")
    if action != "view":
        engine.require(db, me["sub"], f"{e['type']}:{action}", entity_id)
    return e


def _invite(db, me, entity_id: UUID) -> None:
    _entity(db, me, entity_id)
    engine.require(db, me["sub"], "user:invite", entity_id)


@router.get("/resource-types", response_model=list[TypeOut])
def my_types(me: Me, db: Db):
    return rbac.list_types(db, me["app_id"])


@router.get("/roles", response_model=list[RoleOut])
def my_roles(me: Me, db: Db):
    return rbac.list_roles(db, me["app_id"])


@router.get("/entities", response_model=VisibleOut)
def my_entities(me: Me, db: Db):
    """Cây tài nguyên mình xem được, kèm cờ quyền (caps) và loại tạo được bên trong (creatable)."""
    return explorer.visible_entities(db, me["app_id"], VisibleIn(user_id=me["sub"]))


@router.post("/entities", status_code=201, response_model=EntityOut)
def create_entity(body: EntityIn, me: Me, db: Db):
    """Có parent_id: cần `<loại>:create` trên nút cha. Gốc: ai cũng tạo được, người tạo thành chủ sở hữu + admin."""
    if body.parent_id:
        _entity(db, me, body.parent_id)
        engine.require(db, me["sub"], f"{body.type}:create", body.parent_id)
    out = entities.create_entity(db, me["app_id"], me["sub"], body.type, body.name, body.parent_id, body.attrs,
                                 None if body.parent_id else me["sub"])
    db.commit()
    return out


@router.get("/entities/{entity_id}", response_model=EntityOut)
def get_entity(entity_id: UUID, me: Me, db: Db):
    return _entity(db, me, entity_id)


@router.patch("/entities/{entity_id}", response_model=EntityOut)
def update_entity(entity_id: UUID, body: EntityPatch, me: Me, db: Db):
    _entity(db, me, entity_id, "update")
    out = entities.update_entity(db, me["app_id"], me["sub"], entity_id, body.name, body.attrs)
    db.commit()
    return out


@router.delete("/entities/{entity_id}", status_code=204)
def delete_entity(entity_id: UUID, me: Me, db: Db):
    _entity(db, me, entity_id, "delete")
    entities.delete_entity(db, me["app_id"], me["sub"], entity_id)
    db.commit()


@router.get("/entities/{entity_id}/access", response_model=list[AccessOut])
def list_access(entity_id: UUID, me: Me, db: Db):
    _entity(db, me, entity_id)
    return explorer.list_access(db, me["app_id"], entity_id)


@router.post("/entities/{entity_id}/members", status_code=201, response_model=MemberAddedOut)
def add_member(entity_id: UUID, body: MemberIn, me: Me, db: Db):
    _invite(db, me, entity_id)
    out = members.add_member(db, me["app_id"], entity_id, body.model_copy(update={"by_user_id": UUID(me["sub"])}))
    db.commit()
    return out


@router.patch("/entities/{entity_id}/members/{member_id}", status_code=204)
def change_member_role(entity_id: UUID, member_id: UUID, body: MemberPatch, me: Me, db: Db):
    _invite(db, me, entity_id)
    members.change_role(db, me["app_id"], entity_id, member_id, body.model_copy(update={"by_user_id": UUID(me["sub"])}))
    db.commit()


@router.delete("/entities/{entity_id}/members/{member_id}", status_code=204)
def remove_member(entity_id: UUID, member_id: UUID, me: Me, db: Db):
    _invite(db, me, entity_id)
    members.remove_member(db, me["app_id"], entity_id, member_id)
    db.commit()
