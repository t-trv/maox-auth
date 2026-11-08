"""Nhật ký thao tác của app, dưới /apps/{code}/audit (chỉ tài khoản Core)."""

from fastapi import APIRouter

from ...core.db import Db
from ..apps.deps import ViewApp
from .schemas import AuditOut
from .service import list_audit

router = APIRouter(prefix="/api/v1/apps/{code}/audit")


@router.get("", response_model=list[AuditOut])
def audit_log(app: ViewApp, db: Db, limit: int = 100):
    return list_audit(db, app["id"], limit)
