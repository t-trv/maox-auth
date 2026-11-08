"""Quản lý tài khoản của app, dưới /apps/{code}/users (chỉ tài khoản Core)."""

from uuid import UUID

from fastapi import APIRouter

from ...core.db import Db
from ..apps.deps import Actor, ConfigApp, ViewApp
from . import service
from .schemas import AdminUserPatch, AppRoleIn, UserOut

router = APIRouter(prefix="/api/v1/apps/{code}/users")


@router.get("", response_model=list[UserOut])
def list_users(app: ViewApp, db: Db):
    return service.list_users(db, app["id"])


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
