"""Xem manifest mới nhất app đã nộp, dưới /apps/{code} (chỉ tài khoản Core)."""

from fastapi import APIRouter

from ...core.db import Db
from ..apps.deps import ViewApp
from . import service
from .schemas import ManifestStateOut

router = APIRouter(prefix="/api/v1/apps/{code}")


@router.get("/manifest", response_model=ManifestStateOut)
def get_manifest(app: ViewApp, db: Db):
    return service.state(db, app["id"])
