"""Webhook của app: cấu hình, và gửi sự kiện (ký HMAC, thử lại). Không commit trong hàm cấu hình: router commit."""

import hashlib
import hmac
import json
import logging
import secrets

import httpx
from psycopg import Connection

from ...core.config import settings
from ...core.db import job_session
from ..events.service import envelope, event_id

log = logging.getLogger("webhooks")
RETRY_SECONDS = (60, 300, 1800, 7200, 21600)  # lần thử lại thứ n chờ RETRY_SECONDS[n], quá thì cứ 6 giờ một lần
TIMEOUT_SECONDS = 10


def get_config(db: Connection, app_id, secret: str | None = None) -> dict:
    a = db.execute("SELECT webhook_url, webhook_events, webhook_secret IS NOT NULL AS has_secret FROM apps WHERE id = %s", (app_id,)).fetchone()
    n = db.execute("""SELECT count(*) FILTER (WHERE status = 'pending') AS pending, count(*) FILTER (WHERE status = 'failed') AS failed
                      FROM webhook_deliveries WHERE app_id = %s""", (app_id,)).fetchone()
    return {"url": a["webhook_url"], "events": a["webhook_events"], "has_secret": a["has_secret"], "secret": secret, **n}


def set_config(db: Connection, app_id, url: str, events: list[str] | None) -> dict:
    """Đặt địa chỉ nhận; lần đầu tự tạo secret (trả một lần)."""
    fresh = None
    if not db.execute("SELECT webhook_secret FROM apps WHERE id = %s", (app_id,)).fetchone()["webhook_secret"]:
        fresh = "whsec_" + secrets.token_hex(24)
    db.execute("UPDATE apps SET webhook_url = %s, webhook_events = %s, webhook_secret = coalesce(%s, webhook_secret) WHERE id = %s",
               (url, events, fresh, app_id))
    return get_config(db, app_id, fresh)


def rotate_secret(db: Connection, app_id) -> dict:
    fresh = "whsec_" + secrets.token_hex(24)
    db.execute("UPDATE apps SET webhook_secret = %s WHERE id = %s", (fresh, app_id))
    return get_config(db, app_id, fresh)


def clear_config(db: Connection, app_id) -> None:
    db.execute("UPDATE apps SET webhook_url = NULL, webhook_events = NULL, webhook_secret = NULL WHERE id = %s", (app_id,))
    db.execute("UPDATE webhook_deliveries SET status = 'failed', last_error = 'Đã gỡ webhook' WHERE app_id = %s AND status = 'pending'", (app_id,))


def sign(secret: str, body: bytes) -> str:
    return "sha256=" + hmac.new(secret.encode(), body, hashlib.sha256).hexdigest()


def deliver_due(limit: int = 20) -> int:
    """Gửi các sự kiện đến hạn, theo thứ tự; sự kiện sau của cùng một đối tượng chờ sự kiện trước gửi xong. Trả số đã xử lý."""
    done = 0
    with job_session() as db:
        rows = db.execute(
            """SELECT d.event_seq, d.attempts, e.seq, e.type, e.actor, e.data, e.created_at, a.code, a.webhook_url, a.webhook_secret,
                      e.created_at < now() - make_interval(days => %s) AS expired
               FROM webhook_deliveries d JOIN app_events e ON e.seq = d.event_seq JOIN apps a ON a.id = d.app_id
               WHERE d.status = 'pending' AND d.next_attempt_at <= now()
                 AND NOT EXISTS (SELECT 1 FROM webhook_deliveries d2 JOIN app_events e2 ON e2.seq = d2.event_seq
                                 WHERE d2.app_id = d.app_id AND d2.status = 'pending' AND e2.seq < e.seq
                                   AND e2.object_id IS NOT DISTINCT FROM e.object_id)
               ORDER BY e.seq LIMIT %s FOR UPDATE OF d SKIP LOCKED""", (settings.webhook_max_days, limit)).fetchall()
        for r in rows:
            done += 1
            if not r["webhook_url"] or not r["webhook_secret"]:
                db.execute("UPDATE webhook_deliveries SET status = 'failed', last_error = 'App không còn webhook' WHERE event_seq = %s", (r["seq"],))
                continue
            body = json.dumps(envelope(r, r["code"]), ensure_ascii=False).encode()
            status, error = None, None
            try:
                resp = httpx.post(r["webhook_url"], content=body, timeout=TIMEOUT_SECONDS, headers={
                    "Content-Type": "application/json", "X-Maox-Event-Id": event_id(r["seq"]), "X-Maox-Event-Type": r["type"],
                    "X-Maox-Signature": sign(r["webhook_secret"], body)})
                status = resp.status_code
                if not 200 <= status < 300:
                    error = f"HTTP {status}"
            except httpx.HTTPError as e:
                error = type(e).__name__ + (f": {e}" if str(e) else "")
            if error is None:
                db.execute("UPDATE webhook_deliveries SET status = 'done', attempts = attempts + 1, last_status = %s, last_error = NULL, delivered_at = now() WHERE event_seq = %s",
                           (status, r["seq"]))
            elif r["expired"]:
                db.execute("UPDATE webhook_deliveries SET status = 'failed', attempts = attempts + 1, last_status = %s, last_error = %s WHERE event_seq = %s",
                           (status, error, r["seq"]))
                log.warning("webhook bỏ cuộc app=%s event=%s: %s", r["code"], event_id(r["seq"]), error)
            else:
                wait = RETRY_SECONDS[min(r["attempts"], len(RETRY_SECONDS) - 1)]
                db.execute("""UPDATE webhook_deliveries SET attempts = attempts + 1, last_status = %s, last_error = %s,
                                     next_attempt_at = now() + make_interval(secs => %s) WHERE event_seq = %s""", (status, error, wait, r["seq"]))
    return done
