"""Dependency cho router quản trị (chỉ tài khoản Core): người gọi và app họ được phép xem / cấu hình."""

from typing import Annotated

from fastapi import Depends

from ...core.auth import core_user
from ...core.db import Db
from .service import get_app

Core = Annotated[dict, Depends(core_user)]


def _actor(claims: Core) -> str:
    return claims["sub"]


def _view_app(code: str, claims: Core, db: Db) -> dict:
    return get_app(db, claims["sub"], code, "app:view")


def _config_app(code: str, claims: Core, db: Db) -> dict:
    return get_app(db, claims["sub"], code, "app:configure")


Actor = Annotated[str, Depends(_actor)]
ViewApp = Annotated[dict, Depends(_view_app)]
ConfigApp = Annotated[dict, Depends(_config_app)]
