from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field

from ...core.schemas import Out
from ..entities.schemas import EntityIn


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


class SessionCheckIn(BaseModel):
    user_id: UUID
    session_id: UUID  # claim 'sid' của token


class ServiceEntityIn(EntityIn):
    owner_user_id: UUID | None = None  # nút gốc: người này thành chủ sở hữu + admin


class CheckOut(Out):
    allowed: bool


class BatchOut(Out):
    results: list[bool]


class AccessibleOut(Out):
    entity_ids: list[UUID]


class WhoamiOut(Out):
    app_code: str
    key_id: UUID


class SessionActiveOut(Out):
    active: bool
