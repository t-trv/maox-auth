from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, Field

from ...core.schemas import Out


class MemberIn(BaseModel):
    email: str = Field(min_length=3, max_length=320)
    role_code: str
    # Người đang thao tác (tuỳ chọn). Có thì Core kiểm `user:invite` và chống leo quyền: không cấp vai trò chứa quyền mình không có.
    by_user_id: UUID | None = None


class MemberPatch(BaseModel):
    role_code: str
    by_user_id: UUID | None = None


class MemberOut(Out):
    id: UUID
    kind: Literal["member", "invitation"]
    who: str | None = None
    role_code: str
    expires_at: datetime | None = None


class MemberAddedOut(Out):
    kind: Literal["member", "invitation"]
