from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, Field, field_validator

from ...core.schemas import Out
from ..apps.schemas import CODE


class AttrField(BaseModel):
    key: str
    label: str = ""
    type: str = "text"


class TypeIn(BaseModel):
    code: str = Field(pattern=CODE, max_length=64)
    name: str = Field(min_length=1, max_length=200)
    description: str = ""
    is_container: bool = False
    allowed_parent_types: list[str] | None = None
    attr_schema: list[AttrField] = []


class TypePatch(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=200)
    description: str | None = None
    allowed_parent_types: list[str] | None = None
    attr_schema: list[AttrField] | None = None
    archived: bool | None = None


class PermIn(BaseModel):
    type_code: str
    action: str = Field(pattern=CODE, max_length=64)
    name: str = Field(min_length=1, max_length=200)
    description: str | None = Field(default=None, max_length=1000)


class RoleIn(BaseModel):
    code: str = Field(pattern=CODE, max_length=64)
    name: str = Field(min_length=1, max_length=200)
    description: str = ""
    level: int = Field(default=0, ge=0, le=1000)  # cấp bậc, càng lớn càng cao
    permissions: list[str] = []


class RolePermsIn(BaseModel):
    permissions: list[str]


class Rule(BaseModel):
    attr: Literal["time", "weekday", "ip"]
    op: Literal["between", "not_between", "in", "not_in"]
    value: list[str | int]


class Condition(BaseModel):
    all: list[Rule] | None = None
    any: list[Rule] | None = None


class PolicyIn(BaseModel):
    name: str = Field(min_length=1, max_length=200)
    description: str = ""
    effect: Literal["allow", "deny"]
    role_code: str | None = None
    user_id: UUID | None = None
    entity_id: UUID | None = None
    permissions: list[str] = []  # trống = mọi quyền
    condition: Condition | None = None
    enabled: bool = True

    @field_validator("condition")
    @classmethod
    def one_of(cls, v: Condition | None) -> Condition | None:
        if v and (v.all is None) == (v.any is None):
            raise ValueError("condition cần đúng một trong 'all' / 'any'")
        return v


class PolicyPatch(BaseModel):
    enabled: bool


class TypeOut(Out):
    id: UUID
    code: str
    name: str
    description: str = ""
    is_container: bool
    source: str
    allowed_parent_types: list[str] | None = None
    attr_schema: list[AttrField] = []
    archived_at: datetime | None = None
    created_at: datetime


class PermOut(Out):
    code: str
    name: str
    description: str | None = None
    source: str


class RoleOut(Out):
    code: str
    name: str
    description: str = ""
    source: str
    level: int
    permissions: list[str]


class PolicyOut(Out):
    id: UUID
    name: str
    description: str = ""
    effect: str
    condition: Condition | None = None
    enabled: bool
    entity_id: UUID | None = None
    user_id: UUID | None = None
    role_code: str | None = None
    permissions: list[str]
