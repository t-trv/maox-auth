from datetime import datetime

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
    level: int = Field(ge=0, le=1000)  # cấp bậc, bắt buộc; càng lớn càng cao. Chỉ gán / đổi / gỡ được vai trò thấp hơn hẳn cấp của mình
    permissions: list[str] = []  # mã đầy đủ <type>:<action>, có thể trỏ tới quyền có sẵn (vd space:view)


class ManifestIn(BaseModel):
    version: int = Field(ge=1, le=99999)  # tăng dần; không lớn hơn bản đã áp dụng thì bỏ qua cả manifest
    resource_types: list[ManifestType] = []
    permissions: list[ManifestPerm] = []
    roles: list[ManifestRole] = []


class ManifestResult(Out):
    created: list[str]
    updated: list[str]
    archived: list[str]
    removed: list[str]
    kept: list[str]  # vai trò không còn trong manifest nhưng đang được gán nên giữ lại
    skipped: list[str]  # trùng mã với mục có sẵn / tạo tay: bỏ qua, không ghi đè


class ManifestOut(ManifestResult):
    applied: bool  # false: version không tăng so với bản đã áp dụng (không đổi gì), hoặc đang chạy thử
    version: int  # version đang áp dụng
    dry_run: bool = False  # true: chỉ chạy thử, các danh sách trên là những gì SẼ xảy ra, chưa ghi gì
    reason: str | None = None  # VERSION_NOT_HIGHER: version gửi lên không lớn hơn bản đang áp dụng
    content_changed: bool | None = None  # nội dung khác bản đang áp dụng; true kèm VERSION_NOT_HIGHER = quên tăng version


class ManifestHistoryItem(Out):
    version: int
    applied_at: datetime
    result: ManifestResult


class ManifestHistoryOut(ManifestHistoryItem):
    body: ManifestIn


class ManifestStateOut(Out):
    version: int | None
    applied_at: datetime | None
    body: ManifestIn | None
    result: ManifestResult | None
