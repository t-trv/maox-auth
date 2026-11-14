from datetime import datetime
from typing import Annotated, Literal
from uuid import UUID

from pydantic import BaseModel, EmailStr, Field, StringConstraints

from ...core.schemas import Out

Name = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=200)]


class UserIn(BaseModel):
    """Tài khoản do app service tạo: bắt buộc email và họ tên."""
    email: EmailStr
    name: Name
    password: str = Field(min_length=8, max_length=200)
    must_change_password: bool = False


class AdminUserPatch(BaseModel):
    status: Literal["active", "locked"] | None = None
    is_superuser: bool | None = None


class AppRoleIn(BaseModel):
    role_code: str | None = None  # None = bỏ vai trò toàn ứng dụng


class UserPatch(AdminUserPatch):
    name: Name | None = None
    password: str | None = Field(default=None, min_length=8, max_length=200)  # đặt lại mật khẩu: bắt đổi ở lần đăng nhập sau
    must_change_password: bool | None = None


class UserOut(Out):
    id: UUID
    email: str
    name: str
    status: str
    is_superuser: bool
    must_change_password: bool
    last_login_at: datetime | None = None
    created_at: datetime
    deleted_at: datetime | None = None  # có giá trị = đã xoá mềm (status = 'deleted')
    roles: list[str] = []  # vai trò toàn ứng dụng (chỉ có ở danh sách của trang quản trị)
