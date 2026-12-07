"""Mọi endpoint của app service, dưới /service (xác thực bằng API key)."""

from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends

from ...core.auth import require_app_key
from ...core.db import Db
from ...core.exceptions import Forbidden
from ..access import explorer
from ..access.schemas import AccessibleIn, AccessibleOut, AccessOut, BatchIn, BatchOut, CheckIn, CheckOut, VisibleIn, VisibleOut
from ..entities import service as entities
from ..entities.schemas import EntityOut, EntityPatch
from ..invitations import service as invites
from ..invitations.schemas import InviteIn, InviteOut
from ..manifest import service as manifest
from ..manifest.schemas import ManifestIn, ManifestOut
from ..members import service as members
from ..members.schemas import MemberAddedOut, MemberOut, ServiceMemberIn, ServiceMemberPatch
from ..rbac import service as rbac
from ..rbac.schemas import RoleOut, TypeOut
from ..users import service as users
from ..users.schemas import UserIn, UserOut, UserPatch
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
def put_manifest(body: ManifestIn, key: Key, db: Db, dry_run: bool = False):
    """App service nộp loại tài nguyên, quyền, vai trò của mình (idempotent). `?dry_run=true`: chỉ xem sẽ đổi gì, không ghi."""
    out = manifest.apply(db, key["id"], body, dry_run)
    db.rollback() if dry_run else db.commit()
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
    out = service.update_entity(db, key["id"], entity_id, body)
    db.commit()
    return out


@router.delete("/entities/{entity_id}", status_code=204)
def delete_entity(entity_id: UUID, key: Key, db: Db):
    service.delete_entity(db, key["id"], entity_id)
    db.commit()


@router.get("/entities/{entity_id}/members", response_model=list[MemberOut])
def list_members(entity_id: UUID, key: Key, db: Db):
    return members.list_members(db, key["id"], entity_id)


@router.post("/entities/{entity_id}/members", status_code=201, response_model=MemberAddedOut)
def add_member(entity_id: UUID, body: ServiceMemberIn, key: Key, db: Db):
    out = members.add_member(db, key["id"], entity_id, body, body.by_user_id)
    db.commit()
    return out


@router.get("/entities/{entity_id}/access", response_model=list[AccessOut])
def list_access(entity_id: UUID, key: Key, db: Db):
    """Ai có quyền trên tài nguyên: gán trực tiếp, kế thừa từ tổ tiên, lời mời đang chờ."""
    return explorer.list_access(db, key["id"], entity_id)


@router.patch("/entities/{entity_id}/members/{member_id}", status_code=204)
def change_member_role(entity_id: UUID, member_id: UUID, body: ServiceMemberPatch, key: Key, db: Db):
    members.change_role(db, key["id"], entity_id, member_id, body, body.by_user_id)
    db.commit()


@router.delete("/entities/{entity_id}/members/{member_id}", status_code=204)
def remove_member(entity_id: UUID, member_id: UUID, by_user_id: UUID, key: Key, db: Db):
    members.remove_member(db, key["id"], entity_id, member_id, by_user_id)
    db.commit()


# --- tài khoản ------------------------------------------------------------------------------------
@router.post("/users", status_code=201, response_model=UserOut)
def create_user(body: UserIn, key: Key, db: Db):
    out = users.create_user(db, key["id"], **body.model_dump())
    db.commit()
    return out


@router.get("/users/{user_id}", response_model=UserOut)
def get_user(user_id: UUID, key: Key, db: Db):
    return users.get_user(db, key["id"], user_id)


@router.patch("/users/{user_id}", response_model=UserOut)
def update_user(user_id: UUID, body: UserPatch, key: Key, db: Db):
    if body.is_superuser is not None:
        raise Forbidden("SUPERUSER_WEB_ONLY", "Chỉ đặt hoặc bỏ Super User được ở trang quản trị Web Core, không qua API của app")
    out = users.update_user(db, None, key["id"], user_id, body.model_dump(exclude_none=True))
    db.commit()
    return out


@router.delete("/users/{user_id}", status_code=204)
def delete_user(user_id: UUID, key: Key, db: Db):
    """Xoá cứng: app dịch vụ gọi khi chính nó xoá cứng người dùng. Xoá mềm thì app tự giữ ở phía mình, không gọi Core."""
    users.delete_user(db, None, key["id"], user_id)
    db.commit()


# --- lời mời đăng ký (app ở chế độ đăng ký theo lời mời) ------------------------------------------
@router.get("/invitations", response_model=list[InviteOut])
def list_invitations(key: Key, db: Db):
    return invites.list_invites(db, key["id"])


@router.post("/invitations", status_code=201, response_model=InviteOut)
def create_invitation(body: InviteIn, key: Key, db: Db):
    out = invites.create_invite(db, None, key["id"], body.email, body.role)
    db.commit()
    return out


@router.delete("/invitations/{invite_id}", status_code=204)
def delete_invitation(invite_id: UUID, key: Key, db: Db):
    invites.delete_invite(db, None, key["id"], invite_id)
    db.commit()
