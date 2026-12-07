"""Audit log: ghi trong CÙNG transaction với nghiệp vụ (router commit)."""

from psycopg import Connection
from psycopg.types.json import Jsonb

from ...core.config import settings


def audit(db: Connection, app_id, actor, action: str, obj_type: str, obj_id=None, before=None, after=None) -> None:
    db.execute("""INSERT INTO audit_logs (app_id, actor_user_id, action, object_type, object_id, before, after)
                  VALUES (%s, %s, %s, %s, %s, %s, %s)""",
               (app_id, actor, action, obj_type, obj_id,
                Jsonb(before) if before is not None else None, Jsonb(after) if after is not None else None))


def list_audit(db: Connection, app_id, limit: int) -> list[dict]:
    return db.execute("""SELECT l.id, l.action, l.object_type, l.object_id, l.before, l.after, l.created_at,
                                u.email AS actor
                         FROM audit_logs l LEFT JOIN users u ON u.id = l.actor_user_id
                         WHERE l.app_id = %s ORDER BY l.id DESC LIMIT %s""", (app_id, min(limit, 500))).fetchall()


def purge_old_audit(db: Connection) -> int:
    """Job nền: xoá nhật ký cũ hơn hạn giữ. Trả số dòng đã xoá."""
    return db.execute("DELETE FROM audit_logs WHERE created_at < now() - make_interval(days => %s)",
                      (settings.audit_retention_days,)).rowcount
