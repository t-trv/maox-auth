from datetime import datetime
from uuid import UUID

from pydantic import BaseModel


class Out(BaseModel):
    """Gốc của schema đầu ra: dựng từ dòng dict của psycopg, bỏ trường thừa."""


class Created(Out):
    id: UUID
    created_at: datetime | None = None


Json = dict | list | str | int | float | bool | None  # JSON tự do (audit before/after, attrs…)


class HealthOut(Out):
    status: str


class JwksOut(Out):
    keys: list[dict[str, str | list[str]]]
