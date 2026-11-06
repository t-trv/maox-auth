"""API cho app service: cô lập app, entity CRUD."""

from conftest import app_user, uniq


def test_service_entity_crud_and_path(client, api_key):
    app, key = api_key
    h = lambda r: r.json()
    root = h(client.post("/api/v1/service/entities", headers=key, json={"type": "space", "name": "Root", "attrs": {"address": "HN", "junk": "x"}}))
    child = h(client.post("/api/v1/service/entities", headers=key, json={"type": "space", "name": "Child", "parent_id": root["id"]}))
    assert root["attrs"] == {"address": "HN"} and [p["name"] for p in child["path"]] == ["Root"]
    assert client.patch(f"/api/v1/service/entities/{child['id']}", headers=key, json={"name": "C2"}).json()["name"] == "C2"
    assert client.delete(f"/api/v1/service/entities/{root['id']}", headers=key).status_code == 204
    assert client.get(f"/api/v1/service/entities/{child['id']}", headers=key).status_code == 404  # xoá kèm con cháu


def test_entity_type_rules(client, api_key):
    app, key = api_key
    post = lambda **b: client.post("/api/v1/service/entities", headers=key, json=b)
    assert post(type="user", name="x").status_code == 422
    assert post(type="nope", name="x").status_code == 422
    leaf_root = post(type="space", name="r").json()["id"]
    assert post(type="space", name="x", parent_id="00000000-0000-0000-0000-000000000000").status_code == 422
    assert leaf_root


def test_cross_app_isolation(client, owner, make_app):
    def world():
        app = make_app()
        key = {"Authorization": f"Bearer {client.post(f'/api/v1/apps/{app}/keys', headers=owner, json={'name': 'k'}).json()['key']}"}
        _, uid, _ = app_user(client, app)
        ent = client.post("/api/v1/service/entities", headers=key, json={"type": "space", "name": "e"}).json()["id"]
        return key, uid, ent
    (ka, ua, ea), (kb, ub, eb) = world(), world()
    assert client.post("/api/v1/service/check", headers=ka, json={"user_id": ub, "action": "space:view"}).status_code == 404
    assert client.post("/api/v1/service/check", headers=ka, json={"user_id": ua, "action": "space:view", "entity_id": eb}).status_code == 404
    assert client.get(f"/api/v1/service/entities/{eb}", headers=ka).status_code == 404
    assert client.delete(f"/api/v1/service/entities/{eb}", headers=ka).status_code == 404
    assert client.get(f"/api/v1/service/users/{ub}", headers=ka).status_code == 404
    r = client.post("/api/v1/service/check/batch", headers=ka, json={"user_id": ua, "checks": [{"action": "space:view", "entity_id": eb}]})
    assert r.json()["results"] == [False]


def test_session_check(client, api_key):
    app, key = api_key
    email = f"{uniq()}@x.vn"
    uid = client.post("/api/v1/auth/signup", json={"app_code": app, "email": email, "password": "password123"}).json()["user_id"]
    h = client.post("/api/v1/auth/login", json={"app_code": app, "login": email, "password": "password123"}).json()
    import jwt
    sid = jwt.decode(h["access_token"], options={"verify_signature": False})["sid"]
    chk = lambda: client.post("/api/v1/service/sessions/check", headers=key, json={"user_id": uid, "session_id": sid}).json()["active"]
    assert chk()
    client.post("/api/v1/auth/logout", headers={"Authorization": f"Bearer {h['access_token']}"})
    assert not chk()

