from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, Field

from ...core.schemas import Out


class MemberIn(BaseModel):
    email: str = Field(min_length=3, max_length=320)
    role_code: str


class MemberOut(Out):
    id: UUID
    kind: Literal["member", "invitation"]
    who: str | None = None
    role_code: str
    expires_at: datetime | None = None


class MemberAddedOut(Out):
    kind: Literal["member", "invitation"]
