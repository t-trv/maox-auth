from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, EmailStr, Field

from ...core.config import settings
from ...core.schemas import Out


class SignupIn(BaseModel):
    app_code: str = settings.core_app_code
    email: EmailStr
    password: str = Field(min_length=8, max_length=200)
    password_confirm: str = Field(max_length=200)  # nhập lại mật khẩu; phải trùng `password`
    name: str = Field(min_length=1, max_length=200)  # họ và tên: bắt buộc, Core là nơi duy nhất kê khai
    org: str = ""  # chỉ cho maox_core: tên tổ chức (tenant)


class LoginIn(BaseModel):
    app_code: str = settings.core_app_code
    login: str = Field(min_length=1, max_length=320)  # email
    password: str


class RefreshIn(BaseModel):
    refresh_token: str = Field(max_length=200)


class LogoutIn(BaseModel):
    refresh_token: str | None = Field(default=None, max_length=200)


class PasswordIn(BaseModel):
    old_password: str
    new_password: str = Field(min_length=8, max_length=200)


class VerifyEmailIn(BaseModel):
    app_code: str = settings.core_app_code
    email: EmailStr
    code: str = Field(pattern=r"^\d{6}$")


class EmailIn(BaseModel):
    app_code: str = settings.core_app_code
    email: EmailStr


class ResetPasswordIn(VerifyEmailIn):
    new_password: str = Field(min_length=8, max_length=200)


class SignupOut(Out):
    user_id: UUID
    verification_required: bool = True  # tài khoản chỉ đăng nhập được sau khi nhập mã gửi qua email
    tenant_entity_id: UUID | None = None


class TokenOut(Out):
    access_token: str
    token_type: str = "bearer"
    expires_in: int
    refresh_token: str
    must_change_password: bool = False


class TenantBrief(Out):
    id: UUID
    name: str


class MeOut(Out):
    id: UUID
    email: str
    name: str
    status: str
    must_change_password: bool
    created_at: datetime
    app_code: str
    avatar_url: str | None = None  # /media/... trên web-core; None = chưa có ảnh
    tenants: list[TenantBrief] | None = None  # chỉ tài khoản Core
