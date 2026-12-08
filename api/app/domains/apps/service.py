"""Quản trị app (chỉ tài khoản Core): phân quyền bằng chính engine.check trên entity `app` của Core (dogfooding)."""

from uuid import UUID

from psycopg import Connection

from ...core.auth import new_api_key
from ...core.config import settings
from ...core.db import set_fields
from ...core.exceptions import BadRequest, Conflict, Forbidden, Invalid, NotFound
from ..access import engine
from ..events.service import audit
from .bootstrap import bootstrap_app
from .schemas import AppIn

APP_COLS = """a.code, a.name, a.description, a.status, a.created_at, a.access_ttl_minutes, a.signup_mode,
       (SELECT r.code FROM roles r WHERE r.id = a.default_role_id) AS default_role, e.parent_id AS tenant_id,
       (SELECT count(*) FROM users x WHERE x.app_id = a.id)::int AS users,
       (SELECT count(*) FROM entities x WHERE x.app_id = a.id)::int AS entities"""
APP_FROM = "FROM apps a JOIN entities e ON e.id = a.core_entity_id"
APP_ROW = f"SELECT {APP_COLS} {APP_FROM}"


def get_app(db: Connection, user_id, code: str, perm: str) -> dict:
    """App theo mã, nếu user có quyền `perm` (app:view | app:configure | app:share | app:delete) trên entity app của nó trong Core."""
    a = db.execute("SELECT * FROM apps WHERE code = %s", (code,)).fetchone()
    if not a or a["code"] == settings.core_app_code or not engine.check(db, user_id, perm, a["core_entity_id"]):
        raise NotFound("APP_NOT_FOUND", "Không tìm thấy ứng dụng")  # không phân biệt "không có" và "không được xem"
    return a


def list_apps(db: Connection, user_id) -> list[dict]:
    ids = engine.list_accessible(db, user_id, "app:view", "app")
    return db.execute(APP_ROW + " WHERE a.core_entity_id = ANY(%s::uuid[]) ORDER BY a.created_at",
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
    if "signup_mode" in ch and ch["signup_mode"] is None:
        del ch["signup_mode"]
    if "default_role" in ch:
        code = ch.pop("default_role")
        role = db.execute("SELECT id FROM roles WHERE app_id = %s AND code = %s", (a["id"], code)).fetchone() if code else None
        if code and not role:
            raise Invalid("ROLE_UNKNOWN", "Vai trò không tồn tại")
        ch["default_role_id"] = role["id"] if role else None
    set_fields(db, "apps", a["id"], ch)
    if "name" in ch:
        db.execute("UPDATE entities SET name = %s WHERE id = %s", (ch["name"], a["core_entity_id"]))
    audit(db, a["id"], user_id, "app.update", "app", a["id"], after={k: str(v) if k == "default_role_id" and v else v for k, v in ch.items()})


def delete_app(db: Connection, user_id, a: dict, confirm: str) -> None:
    """Xoá cứng: mất mọi dữ liệu của app (người dùng, cây, quyền, nhật ký) và nút `app` trong Core; mã app dùng lại được.
    `confirm` phải trùng mã app để tránh xoá nhầm. Nhật ký ghi vào maox_core vì nhật ký của app cũng bị xoá."""
    if confirm != a["code"]:
        raise BadRequest("CONFIRM_MISMATCH", "Nhập đúng mã ứng dụng để xác nhận xoá")
    db.execute("DELETE FROM apps WHERE id = %s", (a["id"],))
    db.execute("DELETE FROM entities WHERE id = %s", (a["core_entity_id"],))
    core = db.execute("SELECT id FROM apps WHERE code = %s", (settings.core_app_code,)).fetchone()["id"]
    audit(db, core, user_id, "app.delete", "app", None, before={"code": a["code"], "name": a["name"]})


def public_info(db: Connection, code: str) -> dict:
    """Thông tin công khai cho trang đăng nhập của app khách: tên, trạng thái, chế độ đăng ký."""
    a = db.execute("SELECT code, name, status, signup_mode FROM apps WHERE code = %s", (code,)).fetchone()
    if not a or a["code"] == settings.core_app_code:
        raise NotFound("APP_NOT_FOUND", "Không tìm thấy ứng dụng")
    return a


# --- người quản lý app (tài khoản Core) ---------------------------------------------------------
def _core_id(db: Connection):
    return db.execute("SELECT id FROM apps WHERE code = %s", (settings.core_app_code,)).fetchone()["id"]


def list_managers(db: Connection, a: dict) -> list[dict]:
    """Chủ tổ chức (gán ở nút tổ chức, không gỡ ở đây được) và người quản lý (app_manager gán ở nút app)."""
    return db.execute("""SELECT ra.id, u.email, u.name, r.code AS role, ra.entity_id = %(e)s AS removable
                         FROM role_assignments ra JOIN users u ON u.id = ra.user_id JOIN roles r ON r.id = ra.role_id
                         WHERE (r.code = 'app_manager' AND ra.entity_id = %(e)s)
                            OR (r.code = 'tenant_owner' AND ra.entity_id = (SELECT parent_id FROM entities WHERE id = %(e)s))
                         ORDER BY r.level DESC, ra.created_at""", {"e": a["core_entity_id"]}).fetchall()


def add_manager(db: Connection, actor, a: dict, email: str) -> dict:
    """Cho một tài khoản Core khác cùng quản lý app (vai trò app_manager). Người đó phải đăng ký tài khoản Core trước."""
    core = _core_id(db)
    u = db.execute("SELECT id FROM users WHERE app_id = %s AND lower(email) = lower(%s) AND status = 'active'", (core, email)).fetchone()
    if not u:
        raise NotFound("USER_NOT_FOUND", "Chưa có tài khoản Core với email này. Hãy nhờ người đó đăng ký Web Core trước")
    row = db.execute("""INSERT INTO role_assignments (app_id, user_id, role_id, entity_id)
                        SELECT %s, %s, id, %s FROM roles WHERE app_id = %s AND code = 'app_manager'
                        ON CONFLICT DO NOTHING RETURNING id""", (core, u["id"], a["core_entity_id"], core)).fetchone()
    if not row:
        raise Conflict("MANAGER_EXISTS", "Người này đã là người quản lý app")
    audit(db, a["id"], actor, "app.manager.add", "app", a["id"], after={"email": email})
    return next(m for m in list_managers(db, a) if m["id"] == row["id"])


def remove_manager(db: Connection, actor, a: dict, assignment_id: UUID) -> None:
    row = db.execute("""DELETE FROM role_assignments ra USING roles r, users u
                        WHERE ra.id = %s AND ra.entity_id = %s AND r.id = ra.role_id AND r.code = 'app_manager' AND u.id = ra.user_id
                        RETURNING u.email""", (assignment_id, a["core_entity_id"])).fetchone()
    if not row:
        raise NotFound("MANAGER_NOT_FOUND", "Không tìm thấy người quản lý")
    audit(db, a["id"], actor, "app.manager.remove", "app", a["id"], before={"email": row["email"]})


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


def overview(db: Connection, user_id, days: int = 30) -> dict:
    """Số liệu trang Tổng quan Web Core, gộp các app người này xem được: tổng số, từng app, và theo ngày (giờ địa phương)."""
    ids = engine.list_accessible(db, user_id, "app:view", "app")
    by_app = db.execute("""
        SELECT a.code, a.name, a.status,
               (SELECT count(*) FROM users u WHERE u.app_id = a.id)::int AS users,
               (SELECT count(*) FROM users u WHERE u.app_id = a.id AND u.status = 'locked')::int AS locked,
               (SELECT count(*) FROM users u WHERE u.app_id = a.id AND u.created_at > now() - make_interval(days => %(days)s))::int AS new_users,
               (SELECT count(*) FROM users u WHERE u.app_id = a.id AND u.last_login_at > now() - interval '7 days')::int AS active_users,
               (SELECT count(*) FROM entities x WHERE x.app_id = a.id)::int AS entities
        FROM apps a WHERE a.core_entity_id = ANY(%(ids)s::uuid[]) ORDER BY users DESC, a.name""", {"ids": ids, "days": days}).fetchall()
    # Mỗi ngày trong khoảng (kể cả ngày không có gì): người dùng mới và lượt đăng nhập (mỗi lần đăng nhập tạo một phiên).
    daily = db.execute("""
        WITH d AS (SELECT generate_series((now() AT TIME ZONE %(tz)s)::date - (%(days)s - 1), (now() AT TIME ZONE %(tz)s)::date, '1 day')::date AS day),
             mine AS (SELECT id FROM apps WHERE core_entity_id = ANY(%(ids)s::uuid[]))
        SELECT d.day,
               (SELECT count(*) FROM users u WHERE u.app_id IN (SELECT id FROM mine)
                  AND (u.created_at AT TIME ZONE %(tz)s)::date = d.day)::int AS signups,
               (SELECT count(*) FROM user_sessions s JOIN users u ON u.id = s.user_id WHERE u.app_id IN (SELECT id FROM mine)
                  AND (s.created_at AT TIME ZONE %(tz)s)::date = d.day)::int AS logins
        FROM d ORDER BY d.day""", {"ids": ids, "days": days, "tz": settings.policy_tz}).fetchall()
    total = {k: sum(a[k] for a in by_app) for k in ("users", "locked", "new_users", "active_users", "entities")}
    return {"days": days, "apps": len(by_app), "paused_apps": sum(a["status"] != "active" for a in by_app),
            **total, "by_app": by_app, "daily": daily}


def app_stats(db: Connection, app_id, days: int = 30) -> dict:
    """Số liệu theo ngày của một app (giờ địa phương): lượt đăng nhập (mỗi lần tạo một phiên) và tài nguyên được tạo."""
    daily = db.execute("""
        WITH d AS (SELECT generate_series((now() AT TIME ZONE %(tz)s)::date - (%(days)s - 1), (now() AT TIME ZONE %(tz)s)::date, '1 day')::date AS day)
        SELECT d.day,
               (SELECT count(*) FROM user_sessions s JOIN users u ON u.id = s.user_id WHERE u.app_id = %(app)s
                  AND (s.created_at AT TIME ZONE %(tz)s)::date = d.day)::int AS logins,
               (SELECT count(*) FROM entities x WHERE x.app_id = %(app)s
                  AND (x.created_at AT TIME ZONE %(tz)s)::date = d.day)::int AS entities
        FROM d ORDER BY d.day""", {"app": app_id, "days": days, "tz": settings.policy_tz}).fetchall()
    return {"days": days, "daily": daily}
