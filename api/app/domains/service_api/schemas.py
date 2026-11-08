from uuid import UUID

from pydantic import BaseModel

from ...core.schemas import Out
from ..entities.schemas import EntityIn


class SessionCheckIn(BaseModel):
    user_id: UUID
    session_id: UUID  # claim 'sid' của token


class ServiceEntityIn(EntityIn):
    owner_user_id: UUID | None = None  # nút gốc: người này thành chủ sở hữu + admin


class WhoamiOut(Out):
    app_code: str
    key_id: UUID


class SessionActiveOut(Out):
    active: bool
