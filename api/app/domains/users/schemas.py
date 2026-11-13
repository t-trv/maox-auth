from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, EmailStr, Field, model_validator

from ...core.schemas import Out

USERNAME = r"^[a-z0-9][a-z0-9._-]{0,63}$"


class UserIn(BaseModel):
    """Tài khoản do app service tạo: có email, hoặc chỉ username (nhân viên nội bộ không email)."""
    email: EmailStr | None = None
    username: str | None = Field(default=None, pattern=USERNAME)
    name: str = ""
    password: str = Field(min_length=8, max_length=200)
    must_change_password: bool = False

    @model_validator(mode="after")
    def need_login(self) -> "UserIn":
        if not self.email and not self.username:
            raise ValueError("cần email hoặc username")
        return self


class AdminUserPatch(BaseModel):
    status: Literal["active", "locked"] | None = None
    is_superuser: bool | None = None


class AppRoleIn(BaseModel):
    role_code: str | None = None  # None = bỏ vai trò toàn ứng dụng


class UserPatch(AdminUserPatch):
    name: str | None = None
    password: str | None = Field(default=None, min_length=8, max_length=200)  # đặt lại mật khẩu: bắt đổi ở lần đăng nhập sau
    must_change_password: bool | None = None


class UserOut(Out):
    id: UUID
    email: str | None = None
    username: str | None = None
    name: str
    status: str
    is_superuser: bool
    must_change_password: bool
    last_login_at: datetime | None = None
    created_at: datetime
    deleted_at: datetime | None = None  # có giá trị = đã xoá mềm (status = 'deleted')
    roles: list[str] = []  # vai trò toàn ứng dụng (chỉ có ở danh sách của trang quản trị)
