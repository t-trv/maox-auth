from conftest import app_user, svc, uniq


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
    assert client.get(f"/api/v1/service/users/{uid}", headers=key).status_code == 404
