"""Cấu hình webhook của app, dưới /apps/{code}/webhook (tài khoản Core)."""

from fastapi import APIRouter

from ...core.db import Db
from ..apps.deps import ConfigApp, ViewApp
from . import service
from .schemas import WebhookIn, WebhookOut

router = APIRouter(prefix="/api/v1/apps/{code}/webhook")


@router.get("", response_model=WebhookOut)
def get_webhook(app: ViewApp, db: Db):
    return service.get_config(db, app["id"])


@router.put("", response_model=WebhookOut)
def set_webhook(body: WebhookIn, app: ConfigApp, db: Db):
    out = service.set_config(db, app["id"], body.url, body.events)
    db.commit()
    return out


@router.post("/secret", response_model=WebhookOut)
def rotate_secret(app: ConfigApp, db: Db):
    out = service.rotate_secret(db, app["id"])
    db.commit()
    return out


@router.delete("", status_code=204)
def clear_webhook(app: ConfigApp, db: Db):
    service.clear_config(db, app["id"])
    db.commit()
