from uuid import UUID

from fastapi import APIRouter

from ...core.db import Db
from ..events.schemas import AuditOut
from ..events.service import list_audit
from ..users import service as users
from ..users.schemas import AdminUserPatch, UserOut
from . import service
from .deps import Actor, ConfigApp, Core, ViewApp
from .schemas import AppIn, AppOut, AppPatch, KeyCreatedOut, KeyIn, KeyOut

router = APIRouter(prefix="/api/v1/apps")


@router.get("", response_model=list[AppOut])
def list_apps(claims: Core, db: Db):
    return service.list_apps(db, claims["sub"])


@router.post("", status_code=201, response_model=AppOut)
def create_app(body: AppIn, actor: Actor, db: Db):
    out = service.create_app(db, actor, body)
    db.commit()
    return out


@router.get("/{code}", response_model=AppOut)
def get_app(app: ViewApp, db: Db):
    return service.app_detail(db, app["id"])


@router.patch("/{code}", response_model=AppOut)
def update_app(body: AppPatch, app: ConfigApp, actor: Actor, db: Db):
    service.update_app(db, actor, app, body.model_dump(exclude_unset=True))
    db.commit()
    return service.app_detail(db, app["id"])


@router.delete("/{code}", status_code=204)
def delete_app(app: ConfigApp, actor: Actor, db: Db):
    service.delete_app(db, actor, app)
    db.commit()


@router.get("/{code}/users", response_model=list[UserOut])
def list_users(app: ViewApp, db: Db):
    return users.list_users(db, app["id"])


@router.patch("/{code}/users/{user_id}", response_model=UserOut)
def update_user(user_id: UUID, body: AdminUserPatch, app: ConfigApp, actor: Actor, db: Db):
    out = users.update_user(db, actor, app["id"], user_id, body.model_dump(exclude_none=True))
    db.commit()
    return out


@router.get("/{code}/keys", response_model=list[KeyOut])
def list_keys(app: ConfigApp, db: Db):
    return service.list_keys(db, app["id"])


@router.post("/{code}/keys", status_code=201, response_model=KeyCreatedOut)
def create_key(body: KeyIn, app: ConfigApp, actor: Actor, db: Db):
    out = service.create_key(db, actor, app["id"], body.name)
    db.commit()
    return out


@router.delete("/{code}/keys/{key_id}", status_code=204)
def revoke_key(key_id: UUID, app: ConfigApp, actor: Actor, db: Db):
    service.revoke_key(db, actor, app["id"], key_id)
    db.commit()


@router.get("/{code}/audit", response_model=list[AuditOut])
def audit_log(app: ViewApp, db: Db, limit: int = 100):
    return list_audit(db, app["id"], limit)
