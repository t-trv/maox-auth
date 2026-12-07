from datetime import datetime
from uuid import UUID

from ...core.schemas import Json, Out


class AuditOut(Out):
    id: int
    action: str
    object_type: str
    object_id: UUID | None = None
    before: Json = None
    after: Json = None
    created_at: datetime
    actor: str | None = None
