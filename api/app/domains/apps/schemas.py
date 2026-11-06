from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, Field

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


class KeyIn(BaseModel):
    name: str = Field(min_length=1, max_length=100)


class AppOut(Out):
    code: str
    name: str
    description: str
    status: str
    created_at: datetime
    access_ttl_minutes: int | None = None
    tenant_id: UUID | None = None
    users: int
    entities: int


class KeyOut(Out):
    id: UUID
    name: str
    key_prefix: str
    created_at: datetime
    last_used_at: datetime | None = None
    revoked_at: datetime | None = None


class KeyCreatedOut(KeyOut):
    key: str  # key đầy đủ chỉ trả một lần
