from conftest import app_user, mk, svc, uniq


def test_admin_user_list_role_and_audit(client, owner, make_app):
    code = make_app()
    _, uid, email = app_user(client, code)

    users = client.get(f"/api/v1/apps/{code}/users", headers=owner).json()
    me = next(u for u in users if u["id"] == uid)
    assert me["roles"] == [] and me["status"] == "active"

    r = client.put(f"/api/v1/apps/{code}/users/{uid}/role", headers=owner, json={"role_code": "viewer"})
    assert r.status_code == 204
    me = next(u for u in client.get(f"/api/v1/apps/{code}/users", headers=owner).json() if u["id"] == uid)
    assert me["roles"] == ["viewer"]

    client.put(f"/api/v1/apps/{code}/users/{uid}/role", headers=owner, json={"role_code": None})
    me = next(u for u in client.get(f"/api/v1/apps/{code}/users", headers=owner).json() if u["id"] == uid)
    assert me["roles"] == []

    assert client.put(f"/api/v1/apps/{code}/users/{uid}/role", headers=owner, json={"role_code": "nope"}).status_code == 422
    logs = client.get(f"/api/v1/apps/{code}/audit", headers=owner).json()
    assert [l["action"] for l in logs].count("user.role") == 2
    assert logs[0]["id"] > logs[-1]["id"]  # mới nhất trước


def test_audit_limit_and_isolation(client, owner, make_app):
    a, b = make_app(), make_app()
    key = svc(client, owner, a)
    for _ in range(3):
        client.post("/api/v1/service/users", headers=key, json={"email": f"{uniq()}@x.vn", "name": "Nhân viên", "password": "password123"})
    client.post(f"/api/v1/apps/{a}/keys", headers=owner, json={"name": "x"})
    assert any(l["action"] == "api_key.create" for l in client.get(f"/api/v1/apps/{a}/audit", headers=owner).json())
    assert len(client.get(f"/api/v1/apps/{a}/audit?limit=1", headers=owner).json()) == 1
    assert all(l["action"] != "api_key.create" for l in client.get(f"/api/v1/apps/{b}/audit", headers=owner).json())


def test_service_user_crud_and_duplicates(client, owner, make_app):
    code = make_app()
    key = svc(client, owner, code)
    body = {"email": f"{uniq('nv')}@x.vn", "name": "Nhân viên", "password": "password123", "must_change_password": True}
    r = client.post("/api/v1/service/users", headers=key, json=body)
    assert r.status_code == 201 and r.json()["must_change_password"] is True
    uid = r.json()["id"]
    assert client.post("/api/v1/service/users", headers=key, json=body).status_code == 409
    assert client.post("/api/v1/service/users", headers=key, json={"email": f"{uniq()}@x.vn", "password": "password123"}).status_code == 422  # thiếu họ tên
    assert client.post("/api/v1/service/users", headers=key, json={"name": "A", "password": "password123"}).status_code == 422  # thiếu email

    r = client.patch(f"/api/v1/service/users/{uid}", headers=key, json={"name": "Đã sửa", "status": "locked"})
    assert r.json()["name"] == "Đã sửa" and r.json()["status"] == "locked"
    assert client.delete(f"/api/v1/service/users/{uid}", headers=key).status_code == 204
    assert client.get(f"/api/v1/service/users/{uid}", headers=key).status_code == 404  # xoá cứng: không còn gì
    assert client.post("/api/v1/service/users", headers=key, json=body).status_code == 201  # email được dùng lại


def test_core_keeps_no_trash_and_no_webhook(client, owner, make_app):
    """Xoá chỉ đi từ app dịch vụ; Web Core không xoá, không có thùng rác; không còn webhook hay luồng sự kiện."""
    code = make_app()
    key = svc(client, owner, code)
    _, uid, _ = app_user(client, code)
    assert client.delete(f"/api/v1/apps/{code}/users/{uid}", headers=owner).status_code == 405
    assert client.post(f"/api/v1/apps/{code}/users/{uid}/restore", headers=owner).status_code == 404
    assert client.get(f"/api/v1/apps/{code}/webhook", headers=owner).status_code == 404
    assert client.get("/api/v1/service/webhook", headers=key).status_code == 404
    assert client.get("/api/v1/service/events", headers=key).status_code == 404


def test_audit_older_than_retention_is_purged(client, owner, make_app):
    from app.core.db import job_session
    from app.domains.events.service import purge_old_audit

    code = make_app()
    client.post(f"/api/v1/apps/{code}/keys", headers=owner, json={"name": "x"})
    with job_session() as db:
        app_id = db.execute("SELECT id FROM apps WHERE code = %s", (code,)).fetchone()["id"]
        db.execute("""INSERT INTO audit_logs (app_id, action, object_type, created_at)
                      VALUES (%s, 'old.thing', 'app', now() - interval '31 days')""", (app_id,))
        assert purge_old_audit(db) >= 1
    actions = [l["action"] for l in client.get(f"/api/v1/apps/{code}/audit", headers=owner).json()]
    assert "old.thing" not in actions and "api_key.create" in actions


def test_superuser_only_from_web_core_and_audited(client, owner, make_app):
    """B3: app service không đặt được Super User; đặt từ Web Core thì có nhật ký riêng."""
    app = make_app()
    key = svc(client, owner, app)
    _, uid, _ = app_user(client, app)
    r = client.patch(f"/api/v1/service/users/{uid}", headers=key, json={"is_superuser": True})
    assert r.status_code == 403 and r.json()["detail"]["code"] == "SUPERUSER_WEB_ONLY"
    assert client.patch(f"/api/v1/apps/{app}/users/{uid}", headers=owner, json={"is_superuser": True}).json()["is_superuser"] is True
    client.patch(f"/api/v1/apps/{app}/users/{uid}", headers=owner, json={"is_superuser": True})  # đặt lại cùng giá trị: không ghi thêm
    client.patch(f"/api/v1/apps/{app}/users/{uid}", headers=owner, json={"is_superuser": False})
    logs = [a for a in client.get(f"/api/v1/apps/{app}/audit", headers=owner).json() if a["action"] == "user.superuser"]
    assert [a["after"]["is_superuser"] for a in logs] == [False, True]  # mới nhất trước


def test_role_expiry_and_roles_of_user(client, owner, make_app):
    """B6 + B7: gán vai trò có hạn; xem mọi vai trò của một người theo từng nút."""
    app = make_app()
    key = svc(client, owner, app)
    _, uid, _ = app_user(client, app)
    _, uid2, email2 = app_user(client, app)
    root = mk(client, key, "Cửa hàng", uid)
    path = f"/api/v1/service/entities/{root}/members"
    past = "2000-01-01T00:00:00Z"
    bad = client.post(path, headers=key, json={"email": email2, "role_code": "viewer", "by_user_id": uid, "expires_at": past})
    assert bad.status_code == 422  # hạn phải ở tương lai
    ok = client.post(path, headers=key, json={"email": email2, "role_code": "viewer", "by_user_id": uid, "expires_at": "2999-01-01T00:00:00Z"})
    assert ok.status_code in (200, 201)
    assert client.put(f"/api/v1/apps/{app}/users/{uid2}/role", headers=owner, json={"role_code": "operator"}).status_code == 204
    roles = client.get(f"/api/v1/apps/{app}/users/{uid2}/roles", headers=owner).json()
    assert [(r["role_code"], r["entity_name"]) for r in roles] == [("operator", None), ("viewer", "Cửa hàng")]
    assert roles[1]["expires_at"].startswith("2999") and roles[1]["expired"] is False and roles[1]["entity_type"] == "space"
    # đổi hạn / bỏ hạn qua PATCH
    mid = next(m["id"] for m in client.get(path, headers=key).json() if m["who"] == email2)
    assert client.patch(f"{path}/{mid}", headers=key, json={"role_code": "viewer", "by_user_id": uid, "expires_at": None}).status_code == 204
    assert client.get(f"/api/v1/apps/{app}/users/{uid2}/roles", headers=owner).json()[1]["expires_at"] is None
    assert client.get(f"/api/v1/apps/{app}/users/{uid}/roles", headers=owner).status_code == 200


def test_app_role_with_expiry(client, owner, make_app):
    """Vai trò toàn app cũng đặt được ngày hết hạn (ở tương lai)."""
    app = make_app()
    _, uid, _ = app_user(client, app)
    url = f"/api/v1/apps/{app}/users/{uid}/role"
    assert client.put(url, headers=owner, json={"role_code": "viewer", "expires_at": "2000-01-01T00:00:00Z"}).status_code == 422
    assert client.put(url, headers=owner, json={"role_code": "viewer", "expires_at": "2999-01-01T00:00:00Z"}).status_code == 204
    roles = client.get(f"/api/v1/apps/{app}/users/{uid}/roles", headers=owner).json()
    assert roles[0]["role_code"] == "viewer" and roles[0]["expires_at"].startswith("2999")
