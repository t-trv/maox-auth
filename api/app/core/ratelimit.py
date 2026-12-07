"""Giới hạn số lần thử theo giờ (trượt) và xác định IP người dùng thật.
Ghi nhận ở connection riêng (tự commit) để việc đếm vẫn được lưu khi request trả lỗi và router rollback."""

import ipaddress

from fastapi import Request
from fastapi.security import HTTPAuthorizationCredentials
from psycopg import Connection

from .auth import KEY_PREFIX, sha256
from .db import job_session
from .exceptions import AppError

WINDOW = "interval '1 hour'"


class TooMany(AppError):
    status = 429


def count(db: Connection, kind: str, key: str) -> int:
    return db.execute(f"SELECT count(*) AS n FROM rate_events WHERE kind = %s AND key = %s AND created_at > now() - {WINDOW}",
                      (kind, key)).fetchone()["n"]


def hit(kind: str, key: str) -> None:
    with job_session() as c:
        c.execute("INSERT INTO rate_events (kind, key) VALUES (%s, %s)", (kind, key))
        c.execute("DELETE FROM rate_events WHERE created_at < now() - interval '2 hours'")  # dọn dần, bảng không phình


def clear(db: Connection, kind: str, key: str) -> None:
    db.execute("DELETE FROM rate_events WHERE kind = %s AND key = %s", (kind, key))


def client_ip(db: Connection, request: Request, cred: HTTPAuthorizationCredentials | None, app_code: str) -> tuple[str, bool]:
    """(ip, tin cậy). IP người dùng thật chỉ nhận từ header X-Forwarded-For khi request mang API key hợp lệ của CHÍNH app đó
    (backend app gửi sang). Ngược lại dùng IP kết nối trực tiếp (là IP của backend/proxy, không phản ánh người dùng) và tin cậy = False."""
    peer = request.client.host if request.client else "unknown"
    if cred and cred.credentials.startswith(KEY_PREFIX):
        ok = db.execute("""SELECT 1 FROM api_keys k JOIN apps a ON a.id = k.app_id
                           WHERE k.key_hash = %s AND k.revoked_at IS NULL AND a.code = %s""",
                        (sha256(cred.credentials), app_code)).fetchone()
        fwd = request.headers.get("x-forwarded-for", "").split(",")[0].strip()
        if ok and fwd:
            try:
                return str(ipaddress.ip_address(fwd)), True
            except ValueError:
                pass
    return peer, False
