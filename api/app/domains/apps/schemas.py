from datetime import date, datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, EmailStr, Field

from ...core.config import settings
from ...core.schemas import Out

CODE = r"^[a-z][a-z0-9_]*$"


class AppIn(BaseModel):
    code: str = Field(pattern=CODE, max_length=64)
    name: str = Field(min_length=1, max_length=200)
    description: str = ""
    tenant_id: UUID | None = None


class AppPatch(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=200)
    description: str | None = None
    status: Literal["active", "paused"] | None = None
    access_ttl_minutes: int | None = Field(default=None, gt=0, le=settings.jwt_ttl_minutes)
    signup_mode: Literal["public", "invite", "closed"] | None = None
    default_role: str | None = Field(default=None, max_length=64)  # mã vai trò toàn app cho người tự đăng ký; null = không gán


class KeyIn(BaseModel):
    name: str = Field(min_length=1, max_length=100)


class AppOut(Out):
    code: str
    name: str
    description: str
    status: str
    created_at: datetime
    access_ttl_minutes: int | None = None
    signup_mode: str
    default_role: str | None = None
    tenant_id: UUID | None = None
    users: int
    entities: int
    can_share: bool = False   # người đang xem được chia sẻ quyền quản lý app (chỉ có ở chi tiết app)
    can_delete: bool = False  # người đang xem được xoá app (chỉ có ở chi tiết app)


class OverviewAppOut(Out):
    code: str
    name: str
    status: str
    users: int
    locked: int
    new_users: int      # đăng ký trong `days` ngày qua
    active_users: int   # đăng nhập trong 7 ngày qua
    entities: int


class OverviewDayOut(Out):
    day: date
    signups: int
    logins: int


class OverviewOut(Out):
    days: int
    apps: int
    paused_apps: int
    users: int
    locked: int
    new_users: int
    active_users: int
    entities: int
    by_app: list[OverviewAppOut]
    daily: list[OverviewDayOut]


class AppStatsDayOut(Out):
    day: date
    logins: int
    entities: int


class AppStatsOut(Out):
    days: int
    daily: list[AppStatsDayOut]


class AppPublicOut(Out):
    code: str
    name: str
    status: str
    signup_mode: str


class ManagerIn(BaseModel):
    email: EmailStr


class ManagerOut(Out):
    id: UUID
    email: str
    name: str
    role: str         # tenant_owner (chủ) | app_manager (người quản lý)
    removable: bool   # chỉ gỡ được người quản lý, không gỡ chủ


class KeyOut(Out):
    id: UUID
    name: str
    key_prefix: str
    created_at: datetime
    last_used_at: datetime | None = None
    revoked_at: datetime | None = None


class KeyCreatedOut(KeyOut):
    key: str  # key đầy đủ chỉ trả một lần
