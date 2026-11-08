"""App service nộp manifest (loại tài nguyên, quyền, vai trò) lên auth. Idempotent: gửi lại nhiều lần cho cùng kết quả.
Chỉ đụng các mục source='manifest'; mục có sẵn / tạo tay trùng mã -> báo xung đột. Không commit: router commit."""

from psycopg import Connection
from psycopg.types.json import Jsonb

from ...core.exceptions import Conflict, Invalid
from ..events.service import audit
from ..rbac import catalog
from .schemas import ManifestIn


def _clash(kind: str, code: str, source: str) -> Conflict:
    return Conflict("MANIFEST_CONFLICT", f"{kind} '{code}' đã có (nguồn: {source}), manifest không ghi đè được")


def apply(db: Connection, app_id, body: ManifestIn) -> dict:
    out: dict[str, list[str]] = {k: [] for k in ("created", "updated", "archived", "removed", "kept")}
    _types(db, app_id, body, out)
    _perms(db, app_id, body, out)
    _roles(db, app_id, body, out)
    audit(db, app_id, None, "manifest.apply", "app", app_id, after={"version": body.version, **{k: len(v) for k, v in out.items()}})
    return out


def _types(db: Connection, app_id, body: ManifestIn, out: dict) -> None:
    have = {r["code"]: r for r in db.execute("SELECT * FROM resource_types WHERE app_id = %s", (app_id,)).fetchall()}
    known = set(have) | {t.code for t in body.resource_types}
    for t in body.resource_types:
        if bad := [p for p in t.parents or [] if p not in known]:
            raise Invalid("MANIFEST_PARENT_UNKNOWN", f"Loại '{t.code}' trỏ tới loại cha không tồn tại: {', '.join(bad)}")
        row = have.get(t.code)
        schema = [f.model_dump() for f in t.attr_schema]
        if not row:
            catalog.add_type(db, app_id, "manifest", t.code, t.name, description=t.description, container=t.is_container,
                             parents=t.parents, schema=schema)
            out["created"].append(f"type:{t.code}")
        elif row["source"] != "manifest":
            raise _clash("Loại", t.code, row["source"])
        else:
            db.execute("""UPDATE resource_types SET name = %s, description = %s, is_container = %s, allowed_parent_types = %s,
                          attr_schema = %s, archived_at = NULL WHERE id = %s""", (t.name, t.description, t.is_container, t.parents, Jsonb(schema), row["id"]))
            out["updated"].append(f"type:{t.code}")
    mine = {t.code for t in body.resource_types}
    for code, row in have.items():
        if row["source"] == "manifest" and code not in mine and not row["archived_at"]:
            db.execute("UPDATE resource_types SET archived_at = now() WHERE id = %s", (row["id"],))
            out["archived"].append(f"type:{code}")


def _perms(db: Connection, app_id, body: ManifestIn, out: dict) -> None:
    have = {r["code"]: r for r in db.execute("SELECT * FROM permissions WHERE app_id = %s", (app_id,)).fetchall()}
    for p in body.permissions:
        code = f"{p.type}:{p.action}"
        row = have.get(code)
        if not row:
            catalog.add_perm(db, app_id, "manifest", code, p.name, p.description)
            out["created"].append(f"permission:{code}")
        elif row["source"] != "manifest":
            raise _clash("Quyền", code, row["source"])
        else:
            db.execute("UPDATE permissions SET name = %s, description = %s WHERE id = %s", (p.name, p.description, row["id"]))
            out["updated"].append(f"permission:{code}")
    mine = {f"{p.type}:{p.action}" for p in body.permissions}
    for code, row in have.items():
        if row["source"] == "manifest" and code not in mine:
            db.execute("DELETE FROM permissions WHERE id = %s", (row["id"],))
            out["removed"].append(f"permission:{code}")


def _roles(db: Connection, app_id, body: ManifestIn, out: dict) -> None:
    known = {r["code"] for r in db.execute("SELECT code FROM permissions WHERE app_id = %s", (app_id,)).fetchall()}
    have = {r["code"]: r for r in db.execute("SELECT * FROM roles WHERE app_id = %s", (app_id,)).fetchall()}
    for r in body.roles:
        if bad := [c for c in r.permissions if c not in known]:
            raise Invalid("MANIFEST_PERMISSION_UNKNOWN", f"Vai trò '{r.code}' dùng quyền không tồn tại: {', '.join(bad)}")
        row = have.get(r.code)
        if not row:
            rid = catalog.add_role(db, app_id, "manifest", r.code, r.name, r.description)["id"]
            out["created"].append(f"role:{r.code}")
        elif row["source"] != "manifest":
            raise _clash("Vai trò", r.code, row["source"])
        else:
            rid = row["id"]
            db.execute("UPDATE roles SET name = %s, description = %s WHERE id = %s", (r.name, r.description, rid))
            out["updated"].append(f"role:{r.code}")
        catalog.set_role_perms(db, app_id, rid, r.permissions)
    mine = {r.code for r in body.roles}
    for code, row in have.items():
        if row["source"] != "manifest" or code in mine:
            continue
        if db.execute("SELECT 1 FROM role_assignments WHERE role_id = %s LIMIT 1", (row["id"],)).fetchone():
            out["kept"].append(f"role:{code}")
        else:
            db.execute("DELETE FROM roles WHERE id = %s", (row["id"],))
            out["removed"].append(f"role:{code}")
