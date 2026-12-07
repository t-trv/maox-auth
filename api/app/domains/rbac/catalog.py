"""Danh mục loại tài nguyên / quyền / vai trò của một app: phần GHI dùng chung cho bootstrap (builtin), Core (custom) và
manifest. Không commit, không audit: nơi gọi lo."""

from psycopg import Connection
from psycopg.types.json import Jsonb

from ...core.exceptions import Invalid


def add_type(db: Connection, app_id, source: str, code: str, name: str, *, description: str = "", container: bool = False,
             parents: list[str] | None = None, schema: list[dict] | tuple = ()) -> dict:
    return db.execute(
        """INSERT INTO resource_types (app_id, source, code, name, description, is_container, allowed_parent_types, attr_schema)
           VALUES (%s, %s, %s, %s, %s, %s, %s, %s) RETURNING *""",
        (app_id, source, code, name, description, container, parents, Jsonb(list(schema)))).fetchone()


def add_perm(db: Connection, app_id, source: str, code: str, name: str, description: str | None = None) -> None:
    """Quyền '<loại>:<hành động>' của một loại đã có; vai trò admin tự nhận quyền mới."""
    type_code = code.split(":")[0]
    if not db.execute("SELECT 1 FROM resource_types WHERE app_id = %s AND code = %s", (app_id, type_code)).fetchone():
        raise Invalid("TYPE_UNKNOWN", f"Quyền '{code}' thuộc loại không tồn tại")
    perm = db.execute("INSERT INTO permissions (app_id, source, code, name, description) VALUES (%s, %s, %s, %s, %s) RETURNING id",
                      (app_id, source, code, name, description)).fetchone()
    db.execute("INSERT INTO role_permissions (role_id, permission_id) SELECT id, %s FROM roles WHERE app_id = %s AND code = 'admin'",
               (perm["id"], app_id))


def add_crud_perms(db: Connection, app_id, source: str, code: str, name: str) -> None:
    """Quyền xem/tạo/sửa/xoá của một loại. admin tự nhận; operator nhận xem + tạo; viewer nhận xem."""
    for action, label, roles in (("view", "Xem", ("operator", "viewer")), ("create", "Tạo", ("operator",)),
                                 ("update", "Sửa", ()), ("delete", "Xoá", ())):
        add_perm(db, app_id, source, f"{code}:{action}", f"{label} {name.lower()}")
        db.execute("""INSERT INTO role_permissions (role_id, permission_id)
                      SELECT r.id, p.id FROM roles r JOIN permissions p ON p.app_id = r.app_id AND p.code = %s
                      WHERE r.app_id = %s AND r.code = ANY(%s) ON CONFLICT DO NOTHING""", (f"{code}:{action}", app_id, list(roles)))


def add_role(db: Connection, app_id, source: str, code: str, name: str, description: str = "", level: int = 0) -> dict:
    return db.execute("INSERT INTO roles (app_id, source, code, name, description, level) VALUES (%s, %s, %s, %s, %s, %s) RETURNING *",
                      (app_id, source, code, name, description, level)).fetchone()


def set_role_perms(db: Connection, app_id, role_id, codes: list[str]) -> None:
    codes = list(set(codes))
    db.execute("DELETE FROM role_permissions WHERE role_id = %s", (role_id,))
    n = db.execute("INSERT INTO role_permissions (role_id, permission_id) SELECT %s, id FROM permissions WHERE app_id = %s AND code = ANY(%s)",
                   (role_id, app_id, codes)).rowcount
    if n != len(codes):
        raise Invalid("PERMISSION_UNKNOWN", "Có mã quyền không tồn tại")
