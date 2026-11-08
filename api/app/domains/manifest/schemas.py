from pydantic import BaseModel, Field

from ...core.schemas import Out
from ..apps.schemas import CODE
from ..rbac.schemas import AttrField


class ManifestType(BaseModel):
    code: str = Field(pattern=CODE, max_length=64)
    name: str = Field(min_length=1, max_length=200)
    description: str = ""
    is_container: bool = False
    parents: list[str] | None = None
    attr_schema: list[AttrField] = []


class ManifestPerm(BaseModel):
    type: str
    action: str = Field(pattern=CODE, max_length=64)
    name: str = Field(min_length=1, max_length=200)
    description: str | None = Field(default=None, max_length=1000)


class ManifestRole(BaseModel):
    code: str = Field(pattern=CODE, max_length=64)
    name: str = Field(min_length=1, max_length=200)
    description: str = ""
    permissions: list[str] = []  # mã đầy đủ <type>:<action>, có thể trỏ tới quyền có sẵn (vd space:view)


class ManifestIn(BaseModel):
    version: str = Field(default="", max_length=64)
    resource_types: list[ManifestType] = []
    permissions: list[ManifestPerm] = []
    roles: list[ManifestRole] = []


class ManifestOut(Out):
    created: list[str]
    updated: list[str]
    archived: list[str]
    removed: list[str]
    kept: list[str]  # vai trò không còn trong manifest nhưng đang được gán nên giữ lại
