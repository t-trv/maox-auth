"""App service quản lý thành viên và tài khoản: gán vai trò trên tài nguyên, lời mời, tài khoản do app tạo."""
from conftest import app_user, login, mk, signup, svc, uniq, visible


def test_root_owner_gets_admin(client, owner, make_app):
    app = make_app()
    key = svc(client, owner, app)
    _, uid, _ = app_user(client, app)
    assert {r["code"] for r in client.get("/api/v1/service/roles", headers=key).json()} == {"admin", "operator", "viewer"}
    assert {t["code"] for t in client.get("/api/v1/service/types", headers=key).json()} == {"space", "user"}
    root = mk(client, key, "Cửa hàng", uid)
    child = mk(client, key, "Kho", uid, parent=root)
    assert set(visible(client, key, uid)) == {root, child}
    _, uid2, _ = app_user(client, app)
    assert visible(client, key, uid2) == []  # người lạ không thấy gì
    assert client.delete(f"/api/v1/service/entities/{root}", headers=key).status_code == 204
    assert visible(client, key, uid) == []


def test_member_existing_and_invited_before_signup(client, owner, make_app):
    app = make_app()
    key = svc(client, owner, app)
    _, uid, _ = app_user(client, app)
    root = mk(client, key, "S", uid)
    path = f"/api/v1/service/entities/{root}/members"
    _, uid2, email2 = app_user(client, app)  # đã có tài khoản -> gán ngay
    assert client.post(path, headers=key, json={"email": email2, "role_code": "viewer", "by_user_id": uid}).json() == {"kind": "member"}
    assert visible(client, key, uid2) == [root]
    new_email = f"{uniq()}@x.vn"  # chưa có tài khoản -> lời mời, nhận khi đăng ký
    assert client.post(path, headers=key, json={"email": new_email, "role_code": "operator", "by_user_id": uid}).json() == {"kind": "invitation"}
    assert client.post(path, headers=key, json={"email": new_email, "role_code": "nope", "by_user_id": uid}).status_code == 422
    assert {m["kind"] for m in client.get(path, headers=key).json()} == {"member", "invitation"}
    signup(client, app, email=new_email)
    new_uid = client.get("/api/v1/me", headers=login(client, new_email, app)).json()["id"]
    assert visible(client, key, new_uid) == [root]
    assert client.get(path, headers=key).json()[-1]["kind"] == "member"  # lời mời đã thành thành viên thật
    m = next(m for m in client.get(path, headers=key).json() if m["who"] == email2)
    assert client.delete(f"{path}/{m['id']}", headers=key, params={"by_user_id": uid}).status_code == 204
    assert visible(client, key, uid2) == []


def test_service_creates_account(client, owner, make_app):
    app = make_app()
    key = svc(client, owner, app)
    _, uid, _ = app_user(client, app)
    root = mk(client, key, "Shop", uid)
    mail = f"{uniq()}@x.vn"
    body = {"email": mail, "name": "Thu ngân", "password": "matkhau123", "must_change_password": True}
    s = client.post("/api/v1/service/users", headers=key, json=body).json()
    assert s["email"] == mail and s["name"] == "Thu ngân" and s["must_change_password"]
    assert client.post("/api/v1/service/users", headers=key, json=body).status_code == 409
    assert client.post("/api/v1/service/users", headers=key, json={"password": "matkhau123"}).status_code == 422  # thiếu email, họ tên
    assert client.post(f"/api/v1/service/entities/{root}/members", headers=key, json={"email": "x@x.vn", "role_code": "viewer", "by_user_id": uid}).status_code == 201

    hs = login(client, mail, app, "matkhau123")
    assert client.get("/api/v1/me", headers=hs).json()["name"] == "Thu ngân"
    # đặt lại mật khẩu: phiên cũ chết, đăng nhập lại bằng mật khẩu mới
    assert client.patch(f"/api/v1/service/users/{s['id']}", headers=key, json={"password": "matkhau456"}).json()["must_change_password"]
    assert client.get("/api/v1/me", headers=hs).status_code == 401
    login(client, mail, app, "matkhau456")
    # khoá -> không đăng nhập được; tài khoản app khác không đụng được
    client.patch(f"/api/v1/service/users/{s['id']}", headers=key, json={"status": "locked"})
    assert client.post("/api/v1/auth/login", json={"app_code": app, "login": mail, "password": "matkhau456"}).status_code == 403
    other = svc(client, owner, make_app())
    assert client.get(f"/api/v1/service/users/{s['id']}", headers=other).status_code == 404
    assert client.delete(f"/api/v1/service/users/{s['id']}", headers=key).status_code == 204
