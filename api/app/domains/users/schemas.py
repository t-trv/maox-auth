from datetime import datetime
from typing import Annotated, Literal
from uuid import UUID

from pydantic import BaseModel, EmailStr, Field, StringConstraints, field_validator

from ...core.schemas import Out
from ..members.schemas import _future

Name = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=200)]


class UserIn(BaseModel):
    """Tài khoản do app service tạo: bắt buộc email và họ tên."""
    email: EmailStr
    name: Name
    password: str = Field(min_length=8, max_length=200)
    must_change_password: bool = False


class AdminUserPatch(BaseModel):
    status: Literal["active", "locked"] | None = None
    is_superuser: bool | None = None  # chỉ đặt được từ Web Core (tài khoản Core); app service gọi sẽ bị từ chối


class AppRoleIn(BaseModel):
    role_code: str | None = None  # None = bỏ vai trò toàn ứng dụng
    expires_at: datetime | None = None  # vai trò hết hạn lúc này (phải ở tương lai); rỗng = không hết hạn
    _chk = field_validator("expires_at")(_future)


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
    roles: list[str] = []  # vai trò toàn ứng dụng (chỉ có ở danh sách của trang quản trị)


class UserRoleOut(Out):
    """Một vai trò đã gán cho người dùng: entity_id rỗng = áp cho toàn ứng dụng."""
    id: UUID
    role_code: str
    role_name: str
    entity_id: UUID | None = None
    entity_name: str | None = None
    entity_type: str | None = None
    expires_at: datetime | None = None
    expired: bool = False
