"""Quản trị app (chỉ tài khoản Core): phân quyền bằng chính engine.check trên entity `app` của Core (dogfooding)."""

from uuid import UUID

from psycopg import Connection

from ...core.auth import new_api_key
from ...core.config import settings
from ...core.db import set_fields
from ...core.exceptions import BadRequest, Conflict, Forbidden, NotFound
from ..access import engine
from ..events.service import audit
from .bootstrap import bootstrap_app
from .schemas import AppIn

APP_COLS = """a.code, a.name, a.description, a.status, a.created_at, a.access_ttl_minutes, e.parent_id AS tenant_id,
       (SELECT count(*) FROM users x WHERE x.app_id = a.id)::int AS users,
       (SELECT count(*) FROM entities x WHERE x.app_id = a.id)::int AS entities"""
APP_FROM = "FROM apps a JOIN entities e ON e.id = a.core_entity_id"
APP_ROW = f"SELECT {APP_COLS} {APP_FROM}"


def get_app(db: Connection, user_id, code: str, perm: str) -> dict:
    """App theo mã, nếu user có quyền `perm` (app:view | app:configure | app:share) trên entity app của nó trong Core."""
    a = db.execute("SELECT * FROM apps WHERE code = %s AND deleted_at IS NULL", (code,)).fetchone()
    if not a or a["code"] == settings.core_app_code or not engine.check(db, user_id, perm, a["core_entity_id"]):
        raise NotFound("APP_NOT_FOUND", "Không tìm thấy ứng dụng")  # không phân biệt "không có" và "không được xem"
    return a


def list_apps(db: Connection, user_id) -> list[dict]:
    ids = engine.list_accessible(db, user_id, "app:view", "app")
    return db.execute(APP_ROW + " WHERE a.core_entity_id = ANY(%s::uuid[]) AND a.deleted_at IS NULL ORDER BY a.created_at",
                      (ids,)).fetchall()


def app_detail(db: Connection, app_id) -> dict:
    return db.execute(APP_ROW + " WHERE a.id = %s", (app_id,)).fetchone()


def create_app(db: Connection, user_id, body: AppIn) -> dict:
    """Entity `app` dưới tenant (trong Core) + dòng apps + loại/quyền/vai trò mặc định."""
    core = db.execute("SELECT id FROM apps WHERE code = %s", (settings.core_app_code,)).fetchone()["id"]
    tenant_id = body.tenant_id or (db.execute(
        """SELECT ra.entity_id FROM role_assignments ra JOIN roles r ON r.id = ra.role_id AND r.code = 'tenant_owner'
           WHERE ra.user_id = %s ORDER BY ra.created_at LIMIT 1""", (user_id,)).fetchone() or {}).get("entity_id")
    if not tenant_id:
        raise BadRequest("NO_TENANT", "Tài khoản chưa thuộc tổ chức nào")
    if not engine.check(db, user_id, "app:create", tenant_id):
        raise Forbidden("FORBIDDEN", "Bạn không có quyền tạo app trong tổ chức này")
    if db.execute("SELECT 1 FROM apps WHERE code = %s", (body.code,)).fetchone():
        raise Conflict("APP_CODE_TAKEN", f"Mã app '{body.code}' đã tồn tại")
    ent = db.execute("""INSERT INTO entities (app_id, type_id, parent_id, name, owner_user_id)
                        SELECT %s, id, %s, %s, %s FROM resource_types WHERE app_id = %s AND code = 'app' RETURNING id""",
                     (core, tenant_id, body.name, user_id, core)).fetchone()["id"]
    app_id = db.execute("INSERT INTO apps (code, name, description, core_entity_id) VALUES (%s, %s, %s, %s) RETURNING id",
                        (body.code, body.name, body.description, ent)).fetchone()["id"]
    bootstrap_app(db, app_id)
    audit(db, core, user_id, "app.create", "app", app_id, after={"code": body.code})
    return app_detail(db, app_id)


def update_app(db: Connection, user_id, a: dict, ch: dict) -> None:
    set_fields(db, "apps", a["id"], ch)
    if "name" in ch:
        db.execute("UPDATE entities SET name = %s WHERE id = %s", (ch["name"], a["core_entity_id"]))
    audit(db, a["id"], user_id, "app.update", "app", a["id"], after=ch)


def delete_app(db: Connection, user_id, a: dict) -> None:
    """Xoá mềm (deleted_at): ẩn khỏi danh sách, không đăng nhập được nữa."""
    db.execute("UPDATE apps SET deleted_at = now() WHERE id = %s", (a["id"],))
    audit(db, a["id"], user_id, "app.delete", "app", a["id"])


# --- API key -----------------------------------------------------------------------------------
def list_keys(db: Connection, app_id) -> list[dict]:
    return db.execute("""SELECT id, name, key_prefix, created_at, last_used_at, revoked_at FROM api_keys
                         WHERE app_id = %s ORDER BY created_at DESC""", (app_id,)).fetchall()


def create_key(db: Connection, actor, app_id, name: str) -> dict:
    key, prefix, digest = new_api_key()
    row = db.execute("""INSERT INTO api_keys (app_id, name, key_prefix, key_hash) VALUES (%s, %s, %s, %s)
                        RETURNING id, name, key_prefix, created_at""", (app_id, name, prefix, digest)).fetchone()
    audit(db, app_id, actor, "api_key.create", "api_key", row["id"])
    return {**row, "key": key}


def revoke_key(db: Connection, actor, app_id, key_id: UUID) -> None:
    if not db.execute("UPDATE api_keys SET revoked_at = now() WHERE id = %s AND app_id = %s AND revoked_at IS NULL RETURNING id",
                      (key_id, app_id)).fetchone():
        raise NotFound("API_KEY_NOT_FOUND", "Không tìm thấy API key")
    audit(db, app_id, actor, "api_key.revoke", "api_key", key_id)
