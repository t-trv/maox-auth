"""App service nộp manifest (loại tài nguyên, quyền, vai trò) lên auth. Có version số nguyên: không lớn hơn bản đã áp dụng
thì bỏ qua cả manifest. Chỉ đụng các mục source='manifest'; mục có sẵn / tạo tay trùng mã thì bỏ qua (ghi vào `skipped`).
Không commit: router commit."""

import hashlib
import json
import logging

from psycopg import Connection
from psycopg.types.json import Jsonb

from ...core.exceptions import Invalid, NotFound
from ..events.service import audit
from ..rbac import catalog
from .schemas import ManifestIn

KEYS = ("created", "updated", "archived", "removed", "kept", "skipped")
log = logging.getLogger("maox.manifest")


def content_hash(body: ManifestIn) -> str:
    """Mã băm nội dung manifest, không tính `version`: hai bản chỉ khác version thì cùng mã."""
    data = body.model_dump(mode="json")
    data.pop("version")
    return hashlib.sha256(json.dumps(data, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


def apply(db: Connection, app_id, body: ManifestIn, dry_run: bool = False) -> dict:
    """`dry_run`: chạy thử, bỏ qua kiểm version, chỉ trả kết quả sẽ xảy ra; nơi gọi PHẢI rollback, không ghi gì."""
    cur = db.execute("SELECT manifest_version, manifest_hash FROM apps WHERE id = %s FOR UPDATE", (app_id,)).fetchone()
    current, digest = cur["manifest_version"], content_hash(body)
    stale = current is not None and body.version <= current
    if stale and not dry_run:
        changed = cur["manifest_hash"] not in (None, digest)  # cùng version nhưng nội dung khác = quên tăng version
        if changed:
            log.warning("manifest bị bỏ qua: app=%s gửi version %s, đang áp dụng %s, nhưng nội dung đã khác. Hãy tăng version.",
                        app_id, body.version, current)
            audit(db, app_id, None, "manifest.skip", "app", app_id, after={"version": body.version, "current": current, "content_changed": True})
        return {**{k: [] for k in KEYS}, "applied": False, "version": current, "dry_run": False,
                "reason": "VERSION_NOT_HIGHER", "content_changed": changed}
    out: dict[str, list[str]] = {k: [] for k in KEYS}
    _types(db, app_id, body, out)
    _perms(db, app_id, body, out)
    _roles(db, app_id, body, out)
    if dry_run:
        return {**out, "applied": False, "version": current, "dry_run": True, "reason": "VERSION_NOT_HIGHER" if stale else None,
                "content_changed": cur["manifest_hash"] not in (None, digest)}
    dump = Jsonb(body.model_dump(mode="json"))
    db.execute("""UPDATE apps SET manifest_version = %s, manifest_body = %s, manifest_result = %s, manifest_at = now(),
                  manifest_hash = %s WHERE id = %s""", (body.version, dump, Jsonb(out), digest, app_id))
    db.execute("INSERT INTO manifest_history (app_id, version, body, result, hash) VALUES (%s, %s, %s, %s, %s)",
               (app_id, body.version, dump, Jsonb(out), digest))
    audit(db, app_id, None, "manifest.apply", "app", app_id, after={"version": body.version, **{k: len(v) for k, v in out.items()}})
    return {**out, "applied": True, "version": body.version, "dry_run": False, "reason": None, "content_changed": True}


def history(db: Connection, app_id) -> list[dict]:
    """Các bản đã áp dụng, mới nhất trước (không kèm nội dung)."""
    return db.execute("SELECT version, applied_at, result FROM manifest_history WHERE app_id = %s ORDER BY version DESC", (app_id,)).fetchall()


def history_one(db: Connection, app_id, version: int) -> dict:
    row = db.execute("SELECT version, applied_at, body, result FROM manifest_history WHERE app_id = %s AND version = %s", (app_id, version)).fetchone()
    if not row:
        raise NotFound("MANIFEST_VERSION_NOT_FOUND", "Không có bản manifest này trong lịch sử")
    return row


def state(db: Connection, app_id) -> dict:
    r = db.execute("SELECT manifest_version, manifest_at, manifest_body, manifest_result FROM apps WHERE id = %s", (app_id,)).fetchone()
    body = r["manifest_body"]
    if body:  # bản nộp trước khi có `level`: lấy cấp hiện tại trong bảng vai trò
        levels = {x["code"]: x["level"] for x in db.execute("SELECT code, level FROM roles WHERE app_id = %s", (app_id,)).fetchall()}
        body = {**body, "roles": [{**x, "level": x.get("level", levels.get(x["code"], 0))} for x in body.get("roles", [])]}
    return {"version": r["manifest_version"], "applied_at": r["manifest_at"], "body": body, "result": r["manifest_result"]}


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
            out["skipped"].append(f"type:{t.code}")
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
            out["skipped"].append(f"permission:{code}")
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
            rid = catalog.add_role(db, app_id, "manifest", r.code, r.name, r.description, r.level)["id"]
            out["created"].append(f"role:{r.code}")
        elif row["source"] != "manifest":
            out["skipped"].append(f"role:{r.code}")
            continue
        else:
            rid = row["id"]
            db.execute("UPDATE roles SET name = %s, description = %s, level = %s WHERE id = %s", (r.name, r.description, r.level, rid))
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
