"""Quản trị loại tài nguyên / quyền / vai trò / chính sách của app, dưới /apps/{code} (chỉ tài khoản Core)."""

from uuid import UUID

from fastapi import APIRouter

from ...core.db import Db
from ..apps.deps import Actor, ConfigApp, ViewApp
from . import service
from .schemas import (PermIn, PermOut, PolicyIn, PolicyOut, PolicyPatch, RoleIn, RoleOut, RolePermsIn, TypeIn, TypeOut,
                      TypePatch)

router = APIRouter(prefix="/api/v1/apps/{code}")


# --- loại tài nguyên ----------------------------------------------------------------------
@router.get("/types", response_model=list[TypeOut])
def list_types(app: ViewApp, db: Db):
    return service.list_types(db, app["id"])


@router.post("/types", status_code=201, response_model=TypeOut)
def create_type(body: TypeIn, app: ConfigApp, actor: Actor, db: Db):
    out = service.create_type(db, actor, app["id"], body)
    db.commit()
    return out


@router.patch("/types/{type_code}", response_model=TypeOut)
def update_type(type_code: str, body: TypePatch, app: ConfigApp, db: Db):
    out = service.update_type(db, app["id"], type_code, body.model_dump(exclude_unset=True))
    db.commit()
    return out


@router.delete("/types/{type_code}", status_code=204)
def delete_type(type_code: str, app: ConfigApp, actor: Actor, db: Db):
    service.delete_type(db, actor, app["id"], type_code)
    db.commit()


# --- quyền -------------------------------------------------------------------------------------
@router.get("/permissions", response_model=list[PermOut])
def list_permissions(app: ViewApp, db: Db):
    return service.list_permissions(db, app["id"])


@router.post("/permissions", status_code=201, response_model=PermOut)
def create_permission(body: PermIn, app: ConfigApp, actor: Actor, db: Db):
    out = service.create_permission(db, actor, app["id"], body)
    db.commit()
    return out


@router.delete("/permissions/{perm_code}", status_code=204)
def delete_permission(perm_code: str, app: ConfigApp, actor: Actor, db: Db):
    service.delete_permission(db, actor, app["id"], perm_code)
    db.commit()


# --- vai trò ----------------------------------------------------------------------------------------
@router.get("/roles", response_model=list[RoleOut])
def list_roles(app: ViewApp, db: Db):
    return service.list_roles(db, app["id"])


@router.post("/roles", status_code=201, response_model=RoleOut)
def create_role(body: RoleIn, app: ConfigApp, actor: Actor, db: Db):
    out = service.create_role(db, actor, app["id"], body)
    db.commit()
    return out


@router.put("/roles/{role_code}/permissions", response_model=RoleOut)
def set_role_permissions(role_code: str, body: RolePermsIn, app: ConfigApp, actor: Actor, db: Db):
    out = service.set_role_permissions(db, actor, app["id"], role_code, body.permissions)
    db.commit()
    return out


@router.delete("/roles/{role_code}", status_code=204)
def delete_role(role_code: str, app: ConfigApp, actor: Actor, db: Db):
    service.delete_role(db, actor, app["id"], role_code)
    db.commit()


# --- chính sách -----------------------------------------------------------------------------------------
@router.get("/policies", response_model=list[PolicyOut])
def list_policies(app: ViewApp, db: Db):
    return service.list_policies(db, app["id"])


@router.post("/policies", status_code=201, response_model=PolicyOut)
def create_policy(body: PolicyIn, app: ConfigApp, actor: Actor, db: Db):
    out = service.create_policy(db, actor, app["id"], body)
    db.commit()
    return out


@router.patch("/policies/{policy_id}", response_model=PolicyOut)
def toggle_policy(policy_id: UUID, body: PolicyPatch, app: ConfigApp, db: Db):
    out = service.toggle_policy(db, app["id"], policy_id, body.enabled)
    db.commit()
    return out


@router.delete("/policies/{policy_id}", status_code=204)
def delete_policy(policy_id: UUID, app: ConfigApp, actor: Actor, db: Db):
    service.delete_policy(db, actor, app["id"], policy_id)
    db.commit()
