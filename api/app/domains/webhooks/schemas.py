from typing import Annotated

from pydantic import AfterValidator, BaseModel

from ...core.schemas import Out
from ..events.service import EVENT_TYPES


def _http_url(v: str) -> str:
    if not v.startswith(("http://", "https://")):
        raise ValueError("phải bắt đầu bằng http:// hoặc https://")
    return v


def _known(v: list[str] | None) -> list[str] | None:
    bad = [t for t in v or [] if t not in EVENT_TYPES]
    if bad:
        raise ValueError(f"loại sự kiện không có: {', '.join(bad)}")
    return v


class WebhookIn(BaseModel):
    url: Annotated[str, AfterValidator(_http_url)]
    events: Annotated[list[str] | None, AfterValidator(_known)] = None  # None = nhận mọi loại


class WebhookOut(Out):
    url: str | None = None
    events: list[str] | None = None
    has_secret: bool = False
    pending: int = 0   # sự kiện đang chờ gửi / gửi lại
    failed: int = 0    # sự kiện bỏ cuộc (quá hạn thử lại)
    secret: str | None = None  # chỉ có ngay lúc tạo hoặc xoay khoá


class EventOut(Out):
    id: str
    type: str
    created_at: str
    app_code: str
    actor: dict
    data: dict
