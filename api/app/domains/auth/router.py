from typing import Annotated

from fastapi import APIRouter, Depends
from fastapi.security import HTTPAuthorizationCredentials

from ...core.auth import bearer, current_user
from ...core.db import Db
from ...core.exceptions import AppError, Unauthorized
from . import service, sessions
from .schemas import LoginIn, LogoutIn, MeOut, PasswordIn, RefreshIn, SignupIn, SignupOut, TokenOut

router = APIRouter(prefix="/api/v1")
Claims = Annotated[dict, Depends(current_user)]


@router.post("/auth/signup", status_code=201, response_model=SignupOut)
def signup(body: SignupIn, db: Db):
    out = service.signup(db, body)
    db.commit()
    return out


@router.post("/auth/login", response_model=TokenOut)
def login(body: LoginIn, db: Db):
    out = service.login(db, body)
    db.commit()
    return out


@router.post("/auth/refresh", response_model=TokenOut)
def refresh(body: RefreshIn, db: Db):
    out, fail = service.refresh(db, body.refresh_token)
    db.commit()  # cả khi lỗi: việc thu hồi phiên (token bị dùng lại) phải được lưu
    if fail:
        raise fail
    return out


@router.post("/auth/logout", status_code=204)
def logout(db: Db, cred: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer)], body: LogoutIn | None = None):
    """Thu hồi phiên của access token (nếu còn hợp lệ) và/hoặc của refresh token."""
    sid = None
    if cred:
        try:
            sid = current_user(db, cred)["sid"]
        except AppError:
            pass
    rt = body.refresh_token if body else None
    if not sid and not rt:
        raise Unauthorized("TOKEN_MISSING", "Thiếu token")
    sessions.revoke(db, sid, rt)
    db.commit()


@router.get("/me", response_model=MeOut)
def me(claims: Claims, db: Db):
    return service.get_me(db, claims["sub"])


@router.post("/me/password", status_code=204)
def change_password(body: PasswordIn, claims: Claims, db: Db):
    service.change_password(db, claims, body.old_password, body.new_password)
    db.commit()
