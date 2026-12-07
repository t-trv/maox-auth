"""Loại tài nguyên, quyền, vai trò, chính sách của một app (admin từ Core). Không commit: router commit."""

from uuid import UUID

from psycopg import Connection
from psycopg.types.json import Jsonb

from ...core.db import set_fields
from ...core.exceptions import Conflict, Invalid, NotFound
from ..events.service import audit
from . import catalog
from .schemas import PermIn, PolicyIn, RoleIn, TypeIn

ROLES_SQL = """SELECT r.code, r.name, r.description, r.source, r.level,
       coalesce((SELECT array_agg(p.code ORDER BY p.code) FROM role_permissions rp JOIN permissions p ON p.id = rp.permission_id
                 WHERE rp.role_id = r.id), '{}') AS permissions
    FROM roles r WHERE r.app_id = %s"""

POLICY_SQL = """SELECT po.*, (SELECT r.code FROM roles r WHERE r.id = po.role_id) AS role_code FROM policies po WHERE po.app_id = %s"""

MANAGED = {"type": "Loại", "permission": "Quyền", "role": "Vai trò"}


def _one(db: Connection, sql: str, args: tuple, what: str) -> dict:
    row = db.execute(sql, args).fetchone()
    if not row:
        raise NotFound("NOT_FOUND", f"Không tìm thấy {what}")
    return row


def _exists(db: Connection, table: str, app_id, code: str) -> bool:
    return db.execute(f"SELECT 1 FROM {table} WHERE app_id = %s AND code = %s", (app_id, code)).fetchone() is not None


def _only_custom(row: dict, kind: str) -> None:
    if row["source"] != "custom":
        raise Conflict(f"{kind.upper()}_MANAGED", f"{MANAGED[kind]} có sẵn hoặc do manifest của app quản lý, không xoá được")


def find_type(db: Connection, app_id, code: str) -> dict | None:
    return db.execute("SELECT * FROM resource_types WHERE app_id = %s AND code = %s", (app_id, code)).fetchone()


def get_type(db: Connection, app_id, code: str) -> dict:
    return _one(db, "SELECT * FROM resource_types WHERE app_id = %s AND code = %s", (app_id, code), "loại tài nguyên")


def get_role(db: Connection, app_id, code: str) -> dict:
    return _one(db, "SELECT * FROM roles WHERE app_id = %s AND code = %s", (app_id, code), "vai trò")


# --- loại tài nguyên -------------------------------------------------------------------
def list_types(db: Connection, app_id) -> list[dict]:
    return db.execute("SELECT * FROM resource_types WHERE app_id = %s ORDER BY (source = 'builtin') DESC, created_at",
                      (app_id,)).fetchall()


def create_type(db: Connection, actor, app_id, body: TypeIn) -> dict:
    if _exists(db, "resource_types", app_id, body.code):
        raise Conflict("TYPE_EXISTS", "Mã loại đã tồn tại")
    t = catalog.add_type(db, app_id, "custom", body.code, body.name, description=body.description, container=body.is_container,
                         parents=body.allowed_parent_types, schema=[f.model_dump() for f in body.attr_schema])
    catalog.add_crud_perms(db, app_id, "custom", body.code, body.name)  # không có quyền thì không ai tạo được tài nguyên loại này
    audit(db, app_id, actor, "resource_type.create", "resource_type", t["id"], after={"code": body.code})
    return t


def update_type(db: Connection, app_id, type_code: str, ch: dict) -> dict:
    t = get_type(db, app_id, type_code)
    if t["source"] == "manifest" and set(ch) - {"archived"}:
        raise Conflict("TYPE_MANAGED", "Loại do manifest của app quản lý, sửa ở manifest (chỉ ngừng dùng / dùng lại được)")
    if "archived" in ch:
        db.execute("UPDATE resource_types SET archived_at = CASE WHEN %s THEN now() END WHERE id = %s", (ch.pop("archived"), t["id"]))
    if "attr_schema" in ch:
        ch["attr_schema"] = Jsonb(ch["attr_schema"])
    set_fields(db, "resource_types", t["id"], ch)
    return db.execute("SELECT * FROM resource_types WHERE id = %s", (t["id"],)).fetchone()


def delete_type(db: Connection, actor, app_id, type_code: str) -> None:
    t = get_type(db, app_id, type_code)
    _only_custom(t, "type")
    if db.execute("SELECT 1 FROM entities WHERE type_id = %s LIMIT 1", (t["id"],)).fetchone():
        raise Conflict("TYPE_IN_USE", "Còn tài nguyên thuộc loại này; hãy ngừng dùng (archived) thay vì xoá")
    db.execute("DELETE FROM permissions WHERE app_id = %s AND code LIKE %s", (app_id, f"{type_code}:%"))
    db.execute("DELETE FROM resource_types WHERE id = %s", (t["id"],))
    audit(db, app_id, actor, "resource_type.delete", "resource_type", t["id"], before={"code": type_code})


# --- quyền ---------------------------------------------------------------------------------
def list_permissions(db: Connection, app_id) -> list[dict]:
    return db.execute("SELECT code, name, description, source FROM permissions WHERE app_id = %s ORDER BY code", (app_id,)).fetchall()


def create_permission(db: Connection, actor, app_id, body: PermIn) -> dict:
    code = f"{body.type_code}:{body.action}"
    if _exists(db, "permissions", app_id, code):
        raise Conflict("PERMISSION_EXISTS", "Quyền đã tồn tại")
    catalog.add_perm(db, app_id, "custom", code, body.name, body.description)
    audit(db, app_id, actor, "permission.create", "permission", after={"code": code})
    return {"code": code, "name": body.name, "description": body.description, "source": "custom"}


def delete_permission(db: Connection, actor, app_id, perm_code: str) -> None:
    p = _one(db, "SELECT * FROM permissions WHERE app_id = %s AND code = %s", (app_id, perm_code), "quyền")
    _only_custom(p, "permission")
    db.execute("DELETE FROM permissions WHERE id = %s", (p["id"],))
    audit(db, app_id, actor, "permission.delete", "permission", p["id"], before={"code": perm_code})


# --- vai trò -----------------------------------------------------------------------------------
def list_roles(db: Connection, app_id) -> list[dict]:
    return db.execute(ROLES_SQL + " ORDER BY (r.source = 'builtin') DESC, r.created_at", (app_id,)).fetchall()


def _role_out(db: Connection, app_id, role_id) -> dict:
    return db.execute(ROLES_SQL + " AND r.id = %s", (app_id, role_id)).fetchone()


def create_role(db: Connection, actor, app_id, body: RoleIn) -> dict:
    if _exists(db, "roles", app_id, body.code):
        raise Conflict("ROLE_EXISTS", "Mã vai trò đã tồn tại")
    r = catalog.add_role(db, app_id, "custom", body.code, body.name, body.description, body.level)
    catalog.set_role_perms(db, app_id, r["id"], body.permissions)
    audit(db, app_id, actor, "role.create", "role", r["id"], after=body.model_dump())
    return _role_out(db, app_id, r["id"])


def set_role_permissions(db: Connection, actor, app_id, role_code: str, codes: list[str]) -> dict:
    r = get_role(db, app_id, role_code)
    if r["code"] == "admin":
        raise Conflict("ROLE_ADMIN_FIXED", "Vai trò admin luôn có mọi quyền")
    if r["source"] == "manifest":
        raise Conflict("ROLE_MANAGED", "Vai trò do manifest của app quản lý, sửa ở manifest")
    catalog.set_role_perms(db, app_id, r["id"], codes)
    audit(db, app_id, actor, "role.permissions", "role", r["id"], after={"permissions": codes})
    return _role_out(db, app_id, r["id"])


def delete_role(db: Connection, actor, app_id, role_code: str) -> None:
    r = get_role(db, app_id, role_code)
    _only_custom(r, "role")
    db.execute("DELETE FROM roles WHERE id = %s", (r["id"],))
    audit(db, app_id, actor, "role.delete", "role", r["id"], before={"code": role_code})


# --- chính sách -----------------------------------------------------------------------------------
def list_policies(db: Connection, app_id) -> list[dict]:
    return db.execute(POLICY_SQL + " ORDER BY po.created_at", (app_id,)).fetchall()


def create_policy(db: Connection, actor, app_id, body: PolicyIn) -> dict:
    if body.role_code and body.user_id:
        raise Invalid("POLICY_SUBJECT", "Chỉ chọn vai trò HOẶC người dùng")
    role_id = get_role(db, app_id, body.role_code)["id"] if body.role_code else None
    known = db.execute("SELECT count(*) AS n FROM permissions WHERE app_id = %s AND code = ANY(%s)", (app_id, body.permissions)).fetchone()["n"]
    if known != len(set(body.permissions)):
        raise Invalid("PERMISSION_UNKNOWN", "Có mã quyền không tồn tại")
    try:
        with db.transaction():  # savepoint: FK lỗi không làm hỏng transaction của request
            p = db.execute(
                """INSERT INTO policies (app_id, name, description, effect, role_id, user_id, entity_id, permissions, condition, enabled)
                   VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s) RETURNING id""",
                (app_id, body.name, body.description, body.effect, role_id, body.user_id, body.entity_id, body.permissions,
                 Jsonb(body.condition.model_dump(exclude_none=True) if body.condition else {}), body.enabled)).fetchone()
    except Exception as e:  # FK phức hợp: user/entity không thuộc app
        raise Invalid("POLICY_TARGET", "user_id / entity_id không thuộc app") from e
    audit(db, app_id, actor, "policy.create", "policy", p["id"], after={"name": body.name, "effect": body.effect})
    return db.execute(POLICY_SQL + " AND po.id = %s", (app_id, p["id"])).fetchone()


def toggle_policy(db: Connection, app_id, policy_id: UUID, enabled: bool) -> dict:
    if not db.execute("UPDATE policies SET enabled = %s WHERE id = %s AND app_id = %s RETURNING id", (enabled, policy_id, app_id)).fetchone():
        raise NotFound("POLICY_NOT_FOUND", "Không tìm thấy chính sách")
    return db.execute(POLICY_SQL + " AND po.id = %s", (app_id, policy_id)).fetchone()


def delete_policy(db: Connection, actor, app_id, policy_id: UUID) -> None:
    if not db.execute("DELETE FROM policies WHERE id = %s AND app_id = %s RETURNING id", (policy_id, app_id)).fetchone():
        raise NotFound("POLICY_NOT_FOUND", "Không tìm thấy chính sách")
    audit(db, app_id, actor, "policy.delete", "policy", policy_id)
