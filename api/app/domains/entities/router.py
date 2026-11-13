"""Cây tài nguyên của app cho tài khoản Core, dưới /apps/{code}/entities: xem cây và gán vai trò thủ công trên từng nút."""

from uuid import UUID

from fastapi import APIRouter

from ...core.db import Db
from ..access import explorer
from ..access.schemas import AccessOut
from ..apps.deps import ConfigApp, ViewApp
from ..members import service as members
from ..members.schemas import MemberAddedOut, MemberIn, MemberPatch
from .schemas import EntityBriefOut
from .service import get_entity

router = APIRouter(prefix="/api/v1/apps/{code}/entities")


@router.get("", response_model=list[EntityBriefOut])
def list_entities(app: ViewApp, db: Db):
    """Mọi nút của app (danh sách phẳng, web tự dựng cây theo parent_id)."""
    return db.execute(
        """SELECT e.id, t.code AS type, e.name, e.parent_id, e.attrs, e.inherit, e.created_at
           FROM entities e JOIN resource_types t ON t.id = e.type_id WHERE e.app_id = %s ORDER BY e.name""", (app["id"],)).fetchall()


@router.get("/{entity_id}/access", response_model=list[AccessOut])
def list_access(entity_id: UUID, app: ViewApp, db: Db):
    get_entity(db, app["id"], entity_id)
    return explorer.list_access(db, app["id"], entity_id)


# Tài khoản Core cấu hình app nên không kiểm `user:invite` / chống leo quyền (by_user_id luôn rỗng).
@router.post("/{entity_id}/members", status_code=201, response_model=MemberAddedOut)
def add_member(entity_id: UUID, body: MemberIn, app: ConfigApp, db: Db):
    body.by_user_id = None
    out = members.add_member(db, app["id"], entity_id, body)
    db.commit()
    return out


@router.patch("/{entity_id}/members/{member_id}", status_code=204)
def change_member_role(entity_id: UUID, member_id: UUID, body: MemberPatch, app: ConfigApp, db: Db):
    body.by_user_id = None
    members.change_role(db, app["id"], entity_id, member_id, body)
    db.commit()


@router.delete("/{entity_id}/members/{member_id}", status_code=204)
def remove_member(entity_id: UUID, member_id: UUID, app: ConfigApp, db: Db):
    get_entity(db, app["id"], entity_id)
    members.remove_member(db, app["id"], entity_id, member_id)
    db.commit()
