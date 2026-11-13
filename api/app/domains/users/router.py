"""Quản lý tài khoản của app, dưới /apps/{code}/users (chỉ tài khoản Core)."""

from uuid import UUID

from fastapi import APIRouter

from ...core.db import Db
from ..apps.deps import Actor, ConfigApp, ViewApp
from . import service
from .schemas import AdminUserPatch, AppRoleIn, UserOut

router = APIRouter(prefix="/api/v1/apps/{code}/users")


@router.get("", response_model=list[UserOut])
def list_users(app: ViewApp, db: Db, trash: bool = False):
    """Mặc định ẩn người đã xoá; `?trash=true` trả thùng rác."""
    return service.list_users(db, app["id"], trash)


@router.patch("/{user_id}", response_model=UserOut)
def update_user(user_id: UUID, body: AdminUserPatch, app: ConfigApp, actor: Actor, db: Db):
    out = service.update_user(db, actor, app["id"], user_id, body.model_dump(exclude_none=True))
    db.commit()
    return out


@router.put("/{user_id}/role", status_code=204)
def set_user_role(user_id: UUID, body: AppRoleIn, app: ConfigApp, actor: Actor, db: Db):
    """Gán vai trò toàn ứng dụng cho người dùng (áp lên mọi tài nguyên của app)."""
    service.set_app_role(db, actor, app["id"], user_id, body.role_code)
    db.commit()


@router.delete("/{user_id}", status_code=204)
def delete_user(user_id: UUID, app: ConfigApp, actor: Actor, db: Db):
    """Xoá mềm: chuyển vào thùng rác."""
    service.delete_user(db, actor, app["id"], user_id)
    db.commit()


@router.post("/{user_id}/restore", response_model=UserOut)
def restore_user(user_id: UUID, app: ConfigApp, actor: Actor, db: Db):
    out = service.restore_user(db, actor, app["id"], user_id)
    db.commit()
    return out


@router.delete("/{user_id}/purge", status_code=204)
def purge_user(user_id: UUID, app: ConfigApp, actor: Actor, db: Db):
    """Xoá vĩnh viễn một tài khoản đang ở thùng rác."""
    service.purge_user(db, actor, app["id"], user_id)
    db.commit()
