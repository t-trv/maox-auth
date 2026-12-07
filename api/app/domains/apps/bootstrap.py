"""Dựng phần mặc định cho app mới và cho app maox_core (dogfooding)."""

from psycopg import Connection

from ...core.config import settings
from ..rbac import catalog


def _grant(c: Connection, app_id, role: str, pattern: str) -> None:
    """Gán cho vai trò `role` mọi quyền có mã khớp regex `pattern`."""
    c.execute("""INSERT INTO role_permissions (role_id, permission_id)
                 SELECT r.id, p.id FROM roles r JOIN permissions p ON p.app_id = r.app_id
                 WHERE r.app_id = %s AND r.code = %s AND p.code ~ %s ON CONFLICT DO NOTHING""", (app_id, role, pattern))


def bootstrap_app(c: Connection, app_id) -> None:
    """Loại space + user, quyền space:view/create/update/delete + user:invite, vai trò admin (mọi quyền) / operator / viewer."""
    for code, name, level in (("admin", "Quản trị viên", 100), ("operator", "Vận hành", 50), ("viewer", "Người xem", 0)):
        catalog.add_role(c, app_id, "builtin", code, name, level=level)
    catalog.add_type(c, app_id, "builtin", "space", "Space", container=True, schema=[{"key": "address", "label": "Địa chỉ", "type": "text"}])
    catalog.add_type(c, app_id, "builtin", "user", "Người dùng")
    for action, name in (("view", "Xem"), ("create", "Tạo"), ("update", "Sửa"), ("delete", "Xoá")):
        catalog.add_perm(c, app_id, "builtin", f"space:{action}", f"{name} space")
    catalog.add_perm(c, app_id, "builtin", "user:invite", "Mời người dùng")
    _grant(c, app_id, "operator", r":(view|create)$")
    _grant(c, app_id, "viewer", r":view$")


def ensure_core(c: Connection) -> None:
    """Tạo app maox_core nếu chưa có: loại tenant/app, quyền, vai trò tenant_owner / app_manager."""
    if c.execute("SELECT 1 FROM apps WHERE code = %s", (settings.core_app_code,)).fetchone():
        return
    core = c.execute("INSERT INTO apps (code, name) VALUES (%s, 'Maox Core') RETURNING id", (settings.core_app_code,)).fetchone()["id"]
    bootstrap_app(c, core)
    catalog.add_type(c, core, "builtin", "tenant", "Tổ chức", container=True)
    catalog.add_type(c, core, "builtin", "app", "Ứng dụng", parents=["tenant"])
    for perm, name in (("tenant:manage", "Quản lý tổ chức"), ("app:create", "Tạo app"), ("app:view", "Xem app"),
                       ("app:configure", "Cấu hình tài nguyên, quyền, vai trò"), ("app:share", "Chia sẻ quyền quản lý app"),
                       ("app:delete", "Xoá app")):
        catalog.add_perm(c, core, "builtin", perm, name)
    for code, name, level in (("tenant_owner", "Chủ tổ chức", 100), ("app_manager", "Quản lý app", 50)):
        catalog.add_role(c, core, "builtin", code, name, level=level)
    _grant(c, core, "tenant_owner", r"^(tenant|app):")
    _grant(c, core, "app_manager", r"^app:(view|configure)$")
