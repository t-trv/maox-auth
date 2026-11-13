"""Cây tài nguyên do app service (/service/…) quản lý. Không commit: router commit."""

from psycopg import Connection
from psycopg.types.json import Jsonb

from ...core.exceptions import Invalid, NotFound
from ..events.service import actor_service, actor_user, audit, emit
from ..rbac.service import find_type

ENTITY_SQL = """
    SELECT e.id, t.code AS type, e.name, e.parent_id, e.attrs, e.inherit, e.owner_user_id, e.created_at,
           (SELECT jsonb_agg(jsonb_build_object('id', a.id, 'name', a.name, 'type', at.code) ORDER BY s.depth DESC)
            FROM entity_scope(e.id) s JOIN entities a ON a.id = s.entity_id JOIN resource_types at ON at.id = a.type_id
            WHERE s.depth > 0) AS path
    FROM entities e JOIN resource_types t ON t.id = e.type_id WHERE e.app_id = %s AND e.id = %s"""


def get_entity(db: Connection, app_id, entity_id) -> dict:
    e = db.execute(ENTITY_SQL, (app_id, entity_id)).fetchone()
    if not e:
        raise NotFound("ENTITY_NOT_FOUND", "Không tìm thấy tài nguyên")
    e["path"] = e["path"] or []
    return e


def _clean(schema: list[dict] | None, attrs: dict) -> dict:
    keys = {f["key"] for f in schema or []}
    return {k: str(v).strip() for k, v in attrs.items() if k in keys and v and str(v).strip()}


def create_entity(db: Connection, app_id, actor, type_code: str, name: str, parent_id, attrs: dict, owner_id=None, source="user") -> dict:
    """Kiểm tra ràng buộc loại/cha, tạo entity, gán admin cho chủ sở hữu nếu là nút gốc, ghi audit."""
    t = find_type(db, app_id, type_code)
    if not t or t["code"] == "user":
        raise Invalid("TYPE_UNKNOWN", f"Loại '{type_code}' không tồn tại")
    if t["archived_at"]:
        raise Invalid("TYPE_ARCHIVED", f"Loại '{t['name']}' đã ngừng dùng")
    allowed = t["allowed_parent_types"] or []
    if parent_id:
        p = db.execute("""SELECT t.code, t.is_container FROM entities e JOIN resource_types t ON t.id = e.type_id
                          WHERE e.app_id = %s AND e.id = %s""", (app_id, parent_id)).fetchone()
        if not p:
            raise Invalid("PARENT_UNKNOWN", "parent_id không thuộc app")
        if not p["is_container"] or (allowed and p["code"] not in allowed):
            raise Invalid("PARENT_NOT_ALLOWED", f"{t['name']} không đặt được trong loại '{p['code']}'")
    elif allowed or not t["is_container"]:
        raise Invalid("PARENT_REQUIRED", f"{t['name']} phải nằm trong một loại chứa được")
    e = db.execute("""INSERT INTO entities (app_id, type_id, parent_id, name, attrs, owner_user_id)
                      VALUES (%s, %s, %s, %s, %s, %s) RETURNING id""",
                   (app_id, t["id"], parent_id, name.strip(), Jsonb(_clean(t["attr_schema"], attrs)), owner_id)).fetchone()
    if owner_id and not parent_id:
        db.execute("""INSERT INTO role_assignments (app_id, user_id, role_id, entity_id)
                      SELECT %s, %s, id, %s FROM roles WHERE app_id = %s AND code = 'admin'""",
                   (app_id, owner_id, e["id"], app_id))
    audit(db, app_id, actor, "entity.create", "entity", e["id"], after={"type": type_code, "name": name, "source": source})
    return get_entity(db, app_id, e["id"])


def _who(actor, via: dict | None) -> dict:
    return via or (actor_user(actor) if actor else actor_service(None))


def update_entity(db: Connection, app_id, actor, entity_id, name: str | None, attrs: dict | None, source="user", via: dict | None = None) -> dict:
    e = get_entity(db, app_id, entity_id)
    if name is not None:
        db.execute("UPDATE entities SET name = %s WHERE id = %s", (name.strip(), entity_id))
    if attrs is not None:
        schema = db.execute("SELECT t.attr_schema FROM entities e JOIN resource_types t ON t.id = e.type_id WHERE e.id = %s",
                            (entity_id,)).fetchone()["attr_schema"]
        db.execute("UPDATE entities SET attrs = %s WHERE id = %s", (Jsonb(_clean(schema, attrs)), entity_id))
    changes = {k: v for k, v in (("name", name), ("attrs", attrs)) if v is not None}
    audit(db, app_id, actor, "entity.update", "entity", entity_id, before={"name": e["name"]}, after={**changes, "source": source})
    if name is not None and name.strip() != e["name"]:
        emit(db, app_id, "entity.renamed", _who(actor, via), entity_id, {"entity_id": str(entity_id), "name": name.strip()})
    return get_entity(db, app_id, entity_id)


def delete_entity(db: Connection, app_id, actor, entity_id, source="user", via: dict | None = None) -> None:
    e = get_entity(db, app_id, entity_id)
    children = [str(r["id"]) for r in db.execute(
        """WITH RECURSIVE sub AS (SELECT id FROM entities WHERE parent_id = %s
                                  UNION ALL SELECT c.id FROM entities c JOIN sub ON c.parent_id = sub.id) SELECT id FROM sub""", (entity_id,)).fetchall()]
    db.execute("DELETE FROM entities WHERE id = %s", (entity_id,))
    emit(db, app_id, "entity.deleted", _who(actor, via), entity_id, {"entity_id": str(entity_id), "type": e["type"], "child_ids": children})
    audit(db, app_id, actor, "entity.delete", "entity", None, before={"id": str(entity_id), "name": e["name"], "source": source})
