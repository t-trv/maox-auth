from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, EmailStr, Field

from ...core.schemas import Out


class InviteIn(BaseModel):
    email: EmailStr
    role: str = Field(min_length=1, max_length=64)  # mã vai trò toàn app sẽ nhận khi xác minh email


class InviteOut(Out):
    id: UUID
    email: str
    role: str
    expires_at: datetime
    created_at: datetime
