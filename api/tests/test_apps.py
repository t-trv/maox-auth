"""Quản trị app trong Core: dogfooding, cô lập giữa tenant, tài nguyên/quyền/vai trò/API key."""
from conftest import login, signup


def other_owner(client):
    email, _ = signup(client, org="Other")
    return login(client, email)


def test_create_app_bootstraps_defaults(client, owner, make_app):
    code = make_app()
    types = {t["code"] for t in client.get(f"/api/v1/apps/{code}/types", headers=owner).json()}
    roles = {r["code"]: r for r in client.get(f"/api/v1/apps/{code}/roles", headers=owner).json()}
    assert types == {"space", "user"} and set(roles) == {"admin", "operator", "viewer"}
    assert "space:view" in roles["viewer"]["permissions"] and "space:delete" not in roles["operator"]["permissions"]
    assert code in {a["code"] for a in client.get("/api/v1/apps", headers=owner).json()}
    assert client.post("/api/v1/apps", headers=owner, json={"code": code, "name": "x"}).status_code == 409


def test_apps_isolated_between_tenants(client, owner, make_app):
    code = make_app()
    other = other_owner(client)
    assert code not in {a["code"] for a in client.get("/api/v1/apps", headers=other).json()}
    for path in ("types", "roles", "users", "keys", "audit"):
        assert client.get(f"/api/v1/apps/{code}/{path}", headers=other).status_code == 404
    assert client.patch(f"/api/v1/apps/{code}", headers=other, json={"name": "hack"}).status_code == 404


def test_app_user_cannot_use_admin_api(client, make_app):
    code = make_app()
    email, _ = signup(client, code)
    h = login(client, email, code)
    assert client.get("/api/v1/apps", headers=h).status_code == 403


def test_share_app_manager_role_via_core(client, owner, make_app):
    """Cấp app_manager trên entity app cho người khác: họ xem/cấu hình được app đó, nhưng không tạo app."""
    code = make_app()
    email, out = signup(client, org="Tmp")
    mgr = login(client, email)
    assert client.get(f"/api/v1/apps/{code}", headers=mgr).status_code == 404
    import psycopg

    from app.core.config import settings
    with psycopg.connect(settings.database_url) as c:
        c.execute("""INSERT INTO role_assignments (app_id, user_id, role_id, entity_id)
                     SELECT e.app_id, %s, r.id, e.id FROM apps a JOIN entities e ON e.id = a.core_entity_id
                     JOIN roles r ON r.app_id = e.app_id AND r.code = 'app_manager' WHERE a.code = %s""", (out["user_id"], code))
    assert client.get(f"/api/v1/apps/{code}", headers=mgr).status_code == 200
    assert client.patch(f"/api/v1/apps/{code}", headers=mgr, json={"name": "renamed"}).json()["name"] == "renamed"
    assert client.post(f"/api/v1/apps/{code}/keys", headers=mgr, json={"name": "k"}).status_code == 201
    assert client.get("/api/v1/apps", headers=mgr).json()[0]["code"] == code


def test_custom_type_permission_role(client, owner, make_app):
    code = make_app()
    base = f"/api/v1/apps/{code}"
    r = client.post(f"{base}/types", headers=owner,
                    json={"code": "camera", "name": "Camera", "allowed_parent_types": ["space"],
                          "attr_schema": [{"key": "ip", "label": "IP", "type": "text"}]})
    assert r.status_code == 201 and client.post(f"{base}/types", headers=owner, json={"code": "camera", "name": "x"}).status_code == 409
    assert client.post(f"{base}/permissions", headers=owner, json={"type_code": "camera", "action": "ptz", "name": "Xoay camera"}).status_code == 201
    admin = next(r for r in client.get(f"{base}/roles", headers=owner).json() if r["code"] == "admin")
    assert {"camera:view", "camera:ptz"} <= set(admin["permissions"])  # loại mới tự có xem/tạo/sửa/xoá; admin tự nhận quyền mới
    r = client.post(f"{base}/roles", headers=owner, json={"code": "cam_viewer", "name": "Xem cam", "permissions": ["camera:view"]})
    assert r.json()["permissions"] == ["camera:view"]
    assert client.post(f"{base}/roles", headers=owner, json={"code": "bad", "name": "x", "permissions": ["nope:x"]}).status_code == 422
    assert client.put(f"{base}/roles/cam_viewer/permissions", headers=owner, json={"permissions": []}).json()["permissions"] == []
    assert client.put(f"{base}/roles/admin/permissions", headers=owner, json={"permissions": []}).status_code == 409
    assert client.delete(f"{base}/roles/admin", headers=owner).status_code == 409
    assert client.delete(f"{base}/roles/cam_viewer", headers=owner).status_code == 204
    assert client.delete(f"{base}/types/space", headers=owner).status_code == 409


def test_api_key_lifecycle(client, owner, make_app):
    code = make_app()
    k = client.post(f"/api/v1/apps/{code}/keys", headers=owner, json={"name": "svc"}).json()
    h = {"Authorization": f"Bearer {k['key']}"}
    assert client.get("/api/v1/service/whoami", headers=h).json()["app_code"] == code
    listed = client.get(f"/api/v1/apps/{code}/keys", headers=owner).json()
    assert "key" not in listed[0] and listed[0]["last_used_at"]
    assert client.delete(f"/api/v1/apps/{code}/keys/{k['id']}", headers=owner).status_code == 204
    assert client.get("/api/v1/service/whoami", headers=h).status_code == 401
    assert client.get("/api/v1/service/whoami", headers={"Authorization": "Bearer mx_live_nope"}).status_code == 401


def test_pause_and_delete_app(client, owner, make_app):
    code = make_app()
    email, _ = signup(client, code)
    client.patch(f"/api/v1/apps/{code}", headers=owner, json={"status": "paused"})
    assert client.post("/api/v1/auth/login", json={"app_code": code, "login": email, "password": "password123"}).status_code == 403
    assert client.delete(f"/api/v1/apps/{code}", headers=owner).status_code == 400  # thiếu xác nhận
    assert client.delete(f"/api/v1/apps/{code}?confirm=sai", headers=owner).status_code == 400
    assert client.delete(f"/api/v1/apps/{code}?confirm={code}", headers=owner).status_code == 204
    assert client.post("/api/v1/auth/login", json={"app_code": code, "login": email, "password": "password123"}).status_code == 401
    assert code not in {a["code"] for a in client.get("/api/v1/apps", headers=owner).json()}
    # xoá cứng: mã app dùng lại được, app mới không còn người dùng cũ
    r = client.post("/api/v1/apps", headers=owner, json={"code": code, "name": code})
    assert r.status_code == 201 and r.json()["users"] == 0


def test_public_info(client, owner, make_app):
    code = make_app()
    client.patch(f"/api/v1/apps/{code}", headers=owner, json={"signup_mode": "invite"})
    r = client.get(f"/api/v1/apps/{code}/public")  # không cần đăng nhập
    assert r.status_code == 200 and r.json() == {"code": code, "name": code, "status": "active", "signup_mode": "invite"}
    assert client.get("/api/v1/apps/khong_co/public").status_code == 404
    assert client.get("/api/v1/apps/maox_core/public").status_code == 404


def test_share_app_managers(client, owner, make_app):
    """Chủ app mời tài khoản Core khác làm app_manager: họ cấu hình được nhưng không xoá app, không chia sẻ tiếp."""
    code = make_app()
    base = f"/api/v1/apps/{code}"
    assert client.get(base, headers=owner).json()["can_delete"] is True
    email, _ = signup(client, org="Khac")
    mgr = login(client, email)
    assert client.post(f"{base}/managers", headers=owner, json={"email": "chua_co@x.vn"}).status_code == 404
    added = client.post(f"{base}/managers", headers=owner, json={"email": email})
    assert added.status_code == 201 and added.json()["role"] == "app_manager" and added.json()["removable"] is True
    assert client.post(f"{base}/managers", headers=owner, json={"email": email}).status_code == 409
    roles = {m["role"]: m["removable"] for m in client.get(f"{base}/managers", headers=owner).json()}
    assert roles == {"tenant_owner": False, "app_manager": True}

    me = client.get(base, headers=mgr).json()
    assert me["can_share"] is False and me["can_delete"] is False
    assert client.patch(base, headers=mgr, json={"name": "doi_ten"}).status_code == 200
    assert client.delete(f"{base}?confirm={code}", headers=mgr).status_code == 404
    assert client.get(f"{base}/managers", headers=mgr).status_code == 404

    assert client.delete(f"{base}/managers/{added.json()['id']}", headers=owner).status_code == 204
    assert client.get(base, headers=mgr).status_code == 404


def test_lock_user_kills_sessions_and_audit(client, owner, make_app):
    code = make_app()
    email, out = signup(client, code)
    h = login(client, email, code)
    client.patch(f"/api/v1/apps/{code}/users/{out['user_id']}", headers=owner, json={"status": "locked"})
    assert client.get("/api/v1/me", headers=h).status_code == 401
    assert "user.update" in {a["action"] for a in client.get(f"/api/v1/apps/{code}/audit", headers=owner).json()}


def test_policy_validation(client, owner, make_app):
    code = make_app()
    p = f"/api/v1/apps/{code}/policies"
    assert client.post(p, headers=owner, json={"name": "x", "effect": "deny", "condition": {"all": [], "any": []}}).status_code == 422
    assert client.post(p, headers=owner, json={"name": "x", "effect": "deny", "permissions": ["nope:x"]}).status_code == 422
    made = client.post(p, headers=owner, json={"name": "x", "effect": "deny", "permissions": ["space:view"]}).json()
    assert client.patch(f"{p}/{made['id']}", headers=owner, json={"enabled": False}).json()["enabled"] is False
    assert client.delete(f"{p}/{made['id']}", headers=owner).status_code == 204


def test_permission_description(client, owner, make_app):
    code = make_app()
    base = f"/api/v1/apps/{code}/permissions"
    r = client.post(base, headers=owner, json={"type_code": "space", "action": "export", "name": "Xuất", "description": "Xuất dữ liệu ra file"})
    assert r.status_code == 201 and r.json()["description"] == "Xuất dữ liệu ra file"
    r = client.post(base, headers=owner, json={"type_code": "space", "action": "print", "name": "In"})
    assert r.status_code == 201 and r.json()["description"] is None
    perms = {p["code"]: p for p in client.get(base, headers=owner).json()}
    assert perms["space:export"]["description"] == "Xuất dữ liệu ra file"
    assert perms["space:view"]["description"] is None  # quyền có sẵn chưa có mô tả


def test_overview_counts_only_my_apps(client, owner, make_app):
    """Tổng quan Web Core: gộp số liệu các app mình xem được; người ngoài không thấy app của mình."""
    code = make_app()
    email, out = signup(client, code)
    user_h = login(client, email, code)
    client.patch(f"/api/v1/apps/{code}/users/{out['user_id']}", headers=owner, json={"status": "locked"})
    r = client.get("/api/v1/overview", headers=owner)
    assert r.status_code == 200
    o = r.json()
    mine = next(a for a in o["by_app"] if a["code"] == code)
    assert mine == {"code": code, "name": code, "status": "active", "users": 1, "locked": 1, "new_users": 1, "active_users": 1, "entities": mine["entities"]}
    assert o["apps"] == len(o["by_app"]) and o["users"] == sum(a["users"] for a in o["by_app"])
    assert len(o["daily"]) == 30 and o["daily"][-1]["signups"] >= 1 and o["daily"][-1]["logins"] >= 1
    assert len(client.get("/api/v1/overview?days=7", headers=owner).json()["daily"]) == 7
    assert client.get("/api/v1/overview?days=1000", headers=owner).status_code == 422
    other = other_owner(client)
    assert code not in {a["code"] for a in client.get("/api/v1/overview", headers=other).json()["by_app"]}
    assert client.get("/api/v1/overview", headers=user_h).status_code in (401, 403)  # người dùng app khách không vào được (đã khoá thì phiên cũng hết)
