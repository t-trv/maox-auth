from typing import Annotated

from fastapi import APIRouter, BackgroundTasks, Body, Depends, Request
from fastapi.security import HTTPAuthorizationCredentials

from ...core import ratelimit
from ...core.auth import bearer, current_user
from ...core.db import Db
from ...core.exceptions import AppError, BadRequest, Unauthorized
from . import otp, service, sessions
from .schemas import EmailIn, LoginIn, LogoutIn, MeOut, PasswordIn, RefreshIn, ResetPasswordIn, SignupIn, SignupOut, TokenOut, VerifyEmailIn

router = APIRouter(prefix="/api/v1")
Claims = Annotated[dict, Depends(current_user)]
Cred = Annotated[HTTPAuthorizationCredentials | None, Depends(bearer)]


@router.post("/auth/signup", status_code=201, response_model=SignupOut)
def signup(body: SignupIn, db: Db, bg: BackgroundTasks, request: Request, cred: Cred):
    ip, trusted = ratelimit.client_ip(db, request, cred, body.app_code)
    out, code = service.signup(db, body, ip, trusted)
    db.commit()
    if code:
        bg.add_task(otp.send, body.email, "verify", code)  # gửi sau khi trả lời: thời gian phản hồi không phụ thuộc mail
    return out


@router.post("/auth/verify-email", status_code=204)
def verify_email(body: VerifyEmailIn, db: Db):
    ok = service.verify_email(db, body.app_code, body.email, body.code)
    db.commit()  # cả khi sai: số lần thử phải được lưu
    if not ok:
        raise BadRequest("OTP_INVALID", "Mã không đúng hoặc đã hết hạn")


@router.post("/auth/resend-otp", status_code=204)
def resend_otp(body: EmailIn, db: Db, bg: BackgroundTasks):
    """Luôn trả 204 dù email có tồn tại hay đang bị giới hạn gửi lại, để không lộ ai có tài khoản."""
    code = service.resend_verification(db, body.app_code, body.email)
    db.commit()
    if code:
        bg.add_task(otp.send, body.email, "verify", code)


@router.post("/auth/forgot-password", status_code=204)
def forgot_password(body: EmailIn, db: Db, bg: BackgroundTasks, request: Request, cred: Cred):
    """Luôn trả 204, giống nhau dù email có tồn tại hay không (hoặc bị giới hạn)."""
    ip, trusted = ratelimit.client_ip(db, request, cred, body.app_code)
    code = service.forgot_password(db, body.app_code, body.email, ip, trusted)
    db.commit()
    if code:
        bg.add_task(otp.send, body.email, "reset", code)


@router.post("/auth/check-reset-code", status_code=204)
def check_reset_code(body: VerifyEmailIn, db: Db):
    ok = service.check_reset_code(db, body.app_code, body.email, body.code)
    db.commit()
    if not ok:
        raise BadRequest("OTP_INVALID", "Mã không đúng hoặc đã hết hạn")


@router.post("/auth/reset-password", status_code=204)
def reset_password(body: ResetPasswordIn, db: Db):
    ok = service.reset_password(db, body.app_code, body.email, body.code, body.new_password)
    db.commit()
    if not ok:
        raise BadRequest("OTP_INVALID", "Mã không đúng hoặc đã hết hạn")


@router.post("/auth/login", response_model=TokenOut)
def login(body: LoginIn, db: Db, request: Request, cred: Cred):
    ip, _ = ratelimit.client_ip(db, request, cred, body.app_code)
    out = service.login(db, body, ip)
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
def logout(db: Db, cred: Cred, body: LogoutIn | None = None):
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


@router.put("/me/avatar", response_model=MeOut)
def set_avatar(claims: Claims, db: Db, data: Annotated[bytes, Body(media_type="image/*")]):
    """Thân request là chính file ảnh (JPG/PNG/WebP, tối đa 1 MB); web nén về 256px trước khi gửi."""
    service.set_avatar(db, claims["sub"], data)
    db.commit()
    return service.get_me(db, claims["sub"])


@router.delete("/me/avatar", status_code=204)
def remove_avatar(claims: Claims, db: Db):
    service.remove_avatar(db, claims["sub"])
    db.commit()


@router.post("/me/password", status_code=204)
def change_password(body: PasswordIn, claims: Claims, db: Db):
    service.change_password(db, claims, body.old_password, body.new_password)
    db.commit()
