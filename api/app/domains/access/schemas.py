from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field

from ...core.schemas import Out


class Context(BaseModel):
    ip: str | None = None
    time: datetime | None = None


class CheckIn(BaseModel):
    user_id: UUID
    action: str
    entity_id: UUID | None = None
    context: Context | None = None


class CheckItem(BaseModel):
    action: str
    entity_id: UUID | None = None


class BatchIn(BaseModel):
    user_id: UUID
    checks: list[CheckItem] = Field(min_length=1, max_length=500)
    context: Context | None = None


class AccessibleIn(BaseModel):
    user_id: UUID
    action: str
    type: str | None = None
    context: Context | None = None


class CheckOut(Out):
    allowed: bool


class BatchOut(Out):
    results: list[bool]


class AccessibleOut(Out):
    entity_ids: list[UUID]


class VisibleIn(BaseModel):
    user_id: UUID
    context: Context | None = None


class EntityCaps(Out):
    update: bool
    delete: bool
    invite: bool


class VisibleEntityOut(Out):
    id: UUID
    type: str
    name: str
    parent_id: UUID | None = None
    attrs: dict[str, str] = {}
    created_at: datetime
    owner_user_id: UUID | None = None
    owner: str | None = None
    caps: EntityCaps
    creatable: list[str] = []  # loại người dùng tạo được bên trong nút này (<loại>:create)


class VisibleOut(Out):
    items: list[VisibleEntityOut]
    root_types: list[str]  # loại tạo được ở gốc (container không giới hạn cha)


class AccessOut(Out):
    """Một dòng "ai có quyền gì trên tài nguyên này": gán trực tiếp, kế thừa từ tổ tiên, hoặc lời mời đang chờ."""
    id: UUID
    kind: str  # member | invitation
    user_id: UUID | None = None
    who: str | None = None
    role_code: str
    role_name: str
    expires_at: datetime | None = None
    inherited: bool
    source_id: UUID | None = None  # nơi gán vai trò (None = toàn ứng dụng)
    source_name: str | None = None
    is_owner: bool = False
