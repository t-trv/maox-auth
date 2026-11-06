from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field

from ...core.schemas import Out


class EntityIn(BaseModel):
    type: str
    name: str = Field(min_length=1, max_length=200)
    parent_id: UUID | None = None
    attrs: dict[str, str] = {}


class EntityPatch(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=200)
    attrs: dict[str, str] | None = None


class PathItem(Out):
    id: UUID
    name: str
    type: str


class EntityBriefOut(Out):
    id: UUID
    type: str
    name: str
    parent_id: UUID | None = None
    attrs: dict[str, str] = {}
    inherit: bool
    created_at: datetime


class EntityOut(EntityBriefOut):
    owner_user_id: UUID | None = None
    path: list[PathItem] = []
