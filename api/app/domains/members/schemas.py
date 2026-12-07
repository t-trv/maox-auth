from datetime import datetime, timezone
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, Field, field_validator

from ...core.schemas import Out


def _future(v: datetime | None) -> datetime | None:
    if v is not None and (v if v.tzinfo else v.replace(tzinfo=timezone.utc)) <= datetime.now(timezone.utc):
        raise ValueError("Hạn vai trò phải ở tương lai")
    return v


class MemberIn(BaseModel):
    email: str = Field(min_length=3, max_length=320)
    role_code: str
    expires_at: datetime | None = None  # vai trò hết hạn lúc này (phải ở tương lai). Chỉ áp cho người đã có tài khoản; lời mời có hạn riêng 14 ngày
    _chk = field_validator("expires_at")(_future)


class MemberPatch(BaseModel):
    role_code: str
    _chk = field_validator("expires_at")(_future)
    expires_at: datetime | None = None  # có gửi trường này: đặt hạn mới; gửi null: bỏ hạn. Không gửi: giữ nguyên


# App dịch vụ gọi bằng service key: BẮT BUỘC nói ai đang thao tác để Core kiểm `user:invite` và cấp bậc vai trò (chống leo quyền).
class ServiceMemberIn(MemberIn):
    by_user_id: UUID


class ServiceMemberPatch(MemberPatch):
    by_user_id: UUID


class MemberOut(Out):
    id: UUID
    kind: Literal["member", "invitation"]
    who: str | None = None
    role_code: str
    expires_at: datetime | None = None


class MemberAddedOut(Out):
    kind: Literal["member", "invitation"]
