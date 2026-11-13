"""Audit log: ghi trong CÙNG transaction với nghiệp vụ (router commit)."""

from psycopg import Connection
from psycopg.types.json import Jsonb


def audit(db: Connection, app_id, actor, action: str, obj_type: str, obj_id=None, before=None, after=None) -> None:
    db.execute("""INSERT INTO audit_logs (app_id, actor_user_id, action, object_type, object_id, before, after)
                  VALUES (%s, %s, %s, %s, %s, %s, %s)""",
               (app_id, actor, action, obj_type, obj_id,
                Jsonb(before) if before is not None else None, Jsonb(after) if after is not None else None))


def list_audit(db: Connection, app_id, limit: int) -> list[dict]:
    return db.execute("""SELECT l.id, l.action, l.object_type, l.object_id, l.before, l.after, l.created_at,
                                coalesce(u.email, u.username) AS actor
                         FROM audit_logs l LEFT JOIN users u ON u.id = l.actor_user_id
                         WHERE l.app_id = %s ORDER BY l.id DESC LIMIT %s""", (app_id, min(limit, 500))).fetchall()


# --- sự kiện gửi cho app dịch vụ (webhook) ------------------------------------------------------
EVENT_TYPES = ("user.deleted", "user.restored", "user.purged", "user.locked", "user.unlocked", "entity.deleted", "entity.renamed")


def actor_user(user_id) -> dict:
    return {"type": "user", "id": str(user_id)}


def actor_service(key_id) -> dict:
    return {"type": "service", "id": str(key_id) if key_id else None}


ACTOR_SYSTEM = {"type": "system", "id": None}


def event_id(seq: int) -> str:
    return f"evt_{seq:012d}"


def emit(db: Connection, app_id, type_: str, actor: dict, object_id, data: dict) -> None:
    """Ghi sự kiện cùng transaction với nghiệp vụ; nếu app đã đăng ký webhook (và nhận loại này) thì xếp hàng gửi."""
    seq = db.execute("""INSERT INTO app_events (app_id, type, object_id, actor, data) VALUES (%s, %s, %s, %s, %s) RETURNING seq""",
                     (app_id, type_, object_id, Jsonb(actor), Jsonb(data))).fetchone()["seq"]
    db.execute("""INSERT INTO webhook_deliveries (event_seq, app_id)
                  SELECT %s, id FROM apps WHERE id = %s AND webhook_url IS NOT NULL
                                            AND (webhook_events IS NULL OR %s = ANY(webhook_events))""", (seq, app_id, type_))


def envelope(row: dict, app_code: str) -> dict:
    return {"id": event_id(row["seq"]), "type": row["type"], "created_at": row["created_at"].isoformat(), "app_code": app_code,
            "actor": row["actor"], "data": row["data"]}


def list_events(db: Connection, app_id, app_code: str, after: str | None, limit: int, type_: str | None = None) -> list[dict]:
    """Luồng sự kiện của app theo thứ tự tăng dần; `after` là id sự kiện đã xử lý cuối cùng."""
    from ...core.exceptions import Invalid
    try:
        seq = int(after.removeprefix("evt_")) if after else 0
    except ValueError:
        raise Invalid("EVENT_CURSOR_INVALID", "`after` phải là id sự kiện (evt_…)")
    rows = db.execute("""SELECT seq, type, actor, data, created_at FROM app_events
                         WHERE app_id = %s AND seq > %s AND (%s::text IS NULL OR type = %s) ORDER BY seq LIMIT %s""",
                      (app_id, seq, type_, type_, max(1, min(limit, 500)))).fetchall()
    return [envelope(r, app_code) for r in rows]
