from uuid import UUID

from fastapi import APIRouter, Query

from ...core.db import Db
from ..access import engine
from ..invitations import service as invites
from ..invitations.schemas import InviteIn, InviteOut
from . import service
from .deps import Actor, ConfigApp, Core, DeleteApp, ShareApp, ViewApp
from .schemas import AppIn, AppOut, AppPatch, AppPublicOut, AppStatsOut, KeyCreatedOut, KeyIn, KeyOut, ManagerIn, ManagerOut, OverviewOut

router = APIRouter(prefix="/api/v1/apps")
overview_router = APIRouter(prefix="/api/v1/overview")  # đường dẫn riêng: /apps/overview sẽ trùng với app có mã "overview"


@overview_router.get("", response_model=OverviewOut)
def overview(claims: Core, db: Db, days: int = Query(30, ge=7, le=90)):
    """Trang Tổng quan Web Core: số liệu gộp các app người này xem được, kèm số theo ngày."""
    return service.overview(db, claims["sub"], days)


@router.get("", response_model=list[AppOut])
def list_apps(claims: Core, db: Db):
    return service.list_apps(db, claims["sub"])


@router.post("", status_code=201, response_model=AppOut)
def create_app(body: AppIn, actor: Actor, db: Db):
    out = service.create_app(db, actor, body)
    db.commit()
    return out


@router.get("/{code}/public", response_model=AppPublicOut)
def public_info(code: str, db: Db):
    """Không cần đăng nhập: trang đăng nhập của app khách biết tên app và có nên hiện nút Đăng ký."""
    return service.public_info(db, code)


@router.get("/{code}", response_model=AppOut)
def get_app(app: ViewApp, actor: Actor, db: Db):
    return {**service.app_detail(db, app["id"]),
            "can_share": engine.check(db, actor, "app:share", app["core_entity_id"]),
            "can_delete": engine.check(db, actor, "app:delete", app["core_entity_id"])}


@router.get("/{code}/stats", response_model=AppStatsOut)
def app_stats(app: ViewApp, db: Db, days: int = Query(30, ge=7, le=90)):
    """Tab Tổng quan của app: lượt đăng nhập và tài nguyên tạo mới theo ngày."""
    return service.app_stats(db, app["id"], days)


@router.patch("/{code}", response_model=AppOut)
def update_app(body: AppPatch, app: ConfigApp, actor: Actor, db: Db):
    service.update_app(db, actor, app, body.model_dump(exclude_unset=True))
    db.commit()
    return service.app_detail(db, app["id"])


@router.delete("/{code}", status_code=204)
def delete_app(app: DeleteApp, actor: Actor, db: Db, confirm: str = ""):
    """Xoá cứng, không khôi phục được. `?confirm=<mã app>` bắt buộc."""
    service.delete_app(db, actor, app, confirm)
    db.commit()


@router.get("/{code}/managers", response_model=list[ManagerOut])
def list_managers(app: ShareApp, db: Db):
    return service.list_managers(db, app)


@router.post("/{code}/managers", status_code=201, response_model=ManagerOut)
def add_manager(body: ManagerIn, app: ShareApp, actor: Actor, db: Db):
    out = service.add_manager(db, actor, app, body.email)
    db.commit()
    return out


@router.delete("/{code}/managers/{assignment_id}", status_code=204)
def remove_manager(assignment_id: UUID, app: ShareApp, actor: Actor, db: Db):
    service.remove_manager(db, actor, app, assignment_id)
    db.commit()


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


@router.get("/{code}/invitations", response_model=list[InviteOut])
def list_invitations(app: ConfigApp, db: Db):
    return invites.list_invites(db, app["id"])


@router.post("/{code}/invitations", status_code=201, response_model=InviteOut)
def create_invitation(body: InviteIn, app: ConfigApp, actor: Actor, db: Db):
    out = invites.create_invite(db, actor, app["id"], body.email, body.role)
    db.commit()
    return out


@router.delete("/{code}/invitations/{invite_id}", status_code=204)
def delete_invitation(invite_id: UUID, app: ConfigApp, actor: Actor, db: Db):
    invites.delete_invite(db, actor, app["id"], invite_id)
    db.commit()
