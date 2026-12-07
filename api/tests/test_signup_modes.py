"""Chế độ đăng ký theo app (public / invite / closed), vai trò mặc định, lời mời đăng ký."""

from conftest import last_code, login, signup, uniq

from app.core.db import job_session

BASE = "/api/v1"


def set_app(client, owner, code, **body):
    r = client.patch(f"{BASE}/apps/{code}", headers=owner, json=body)
    assert r.status_code == 200, r.text
    return r.json()


def app_roles(email, app_code):
    """Mã vai trò toàn app của user."""
    with job_session() as c:
        return sorted(r["code"] for r in c.execute(
            """SELECT r.code FROM role_assignments ra JOIN roles r ON r.id = ra.role_id JOIN users u ON u.id = ra.user_id
               JOIN apps a ON a.id = u.app_id WHERE a.code = %s AND lower(u.email) = lower(%s) AND ra.entity_id IS NULL""",
            (app_code, email)).fetchall())


def raw_signup(client, app_code, email):
    return client.post(f"{BASE}/auth/signup", json={"app_code": app_code, "email": email, "password": "password123",
                                                    "password_confirm": "password123", "name": "Người Thử"})


def test_default_is_public_and_unchanged(client, owner, make_app):
    code = make_app()
    a = client.get(f"{BASE}/apps/{code}", headers=owner).json()
    assert a["signup_mode"] == "public" and a["default_role"] is None
    email, _ = signup(client, code)
    assert app_roles(email, code) == []  # không cấu hình thì không có vai trò, như trước


def test_closed_rejects_signup(client, owner, make_app):
    code = make_app()
    set_app(client, owner, code, signup_mode="closed")
    r = raw_signup(client, code, f"{uniq()}@x.vn")
    assert r.status_code == 403 and r.json()["detail"] == {"code": "SIGNUP_CLOSED", "message": "Bạn không được phép đăng ký"}


def test_invite_only_requires_invitation_and_grants_role_on_verify(client, owner, make_app):
    code = make_app()
    set_app(client, owner, code, signup_mode="invite")
    email = f"{uniq()}@x.vn"
    mixed = email.split("@")[0].upper() + "@x.vn"  # phần tên viết hoa: không phân biệt hoa/thường
    r = raw_signup(client, code, email)
    assert r.status_code == 403 and r.json()["detail"] == {"code": "SIGNUP_NOT_INVITED", "message": "Bạn chưa được phép đăng ký"}

    inv = client.post(f"{BASE}/apps/{code}/invitations", headers=owner, json={"email": mixed, "role": "operator"})
    assert inv.status_code == 201 and inv.json()["role"] == "operator", inv.text
    assert client.get(f"{BASE}/apps/{code}/invitations", headers=owner).json()[0]["email"] == email

    _, out = signup(client, code, email=mixed, verify=False)
    assert app_roles(email, code) == []  # chưa xác minh email thì chưa có vai trò
    assert client.post(f"{BASE}/auth/verify-email", json={"app_code": code, "email": mixed, "code": last_code(mixed)}).status_code == 204
    assert app_roles(email, code) == ["operator"]
    assert client.get(f"{BASE}/apps/{code}/invitations", headers=owner).json() == []  # lời mời đã dùng
    login(client, mixed, code)


def test_expired_invitation_rejected(client, owner, make_app):
    code = make_app()
    set_app(client, owner, code, signup_mode="invite")
    email = f"{uniq()}@x.vn"
    client.post(f"{BASE}/apps/{code}/invitations", headers=owner, json={"email": email, "role": "viewer"})
    with job_session() as c:
        c.execute("UPDATE app_invitations SET expires_at = now() - interval '1 minute' WHERE lower(email) = %s", (email,))
    assert raw_signup(client, code, email).json()["detail"]["code"] == "SIGNUP_NOT_INVITED"
    assert client.get(f"{BASE}/apps/{code}/invitations", headers=owner).json() == []


def test_invitation_lasts_7_days_and_reinvite_changes_role(client, owner, make_app):
    code = make_app()
    email = f"{uniq()}@x.vn"
    a = client.post(f"{BASE}/apps/{code}/invitations", headers=owner, json={"email": email, "role": "viewer"}).json()
    b = client.post(f"{BASE}/apps/{code}/invitations", headers=owner, json={"email": email, "role": "admin"}).json()
    assert a["id"] == b["id"] and b["role"] == "admin"
    with job_session() as c:
        days = c.execute("SELECT extract(epoch FROM expires_at - now()) / 86400 AS d FROM app_invitations WHERE id = %s", (b["id"],)).fetchone()["d"]
    assert 6.99 < float(days) <= 7


def test_invitation_validation_and_delete(client, owner, make_app):
    code = make_app()
    assert client.post(f"{BASE}/apps/{code}/invitations", headers=owner, json={"email": "a@x.vn", "role": "khong_co"}).status_code == 422
    existing, _ = signup(client, code)
    r = client.post(f"{BASE}/apps/{code}/invitations", headers=owner, json={"email": existing, "role": "viewer"})
    assert r.status_code == 409 and r.json()["detail"]["code"] == "EMAIL_TAKEN"
    inv = client.post(f"{BASE}/apps/{code}/invitations", headers=owner, json={"email": "b@x.vn", "role": "viewer"}).json()
    assert client.delete(f"{BASE}/apps/{code}/invitations/{inv['id']}", headers=owner).status_code == 204
    assert client.delete(f"{BASE}/apps/{code}/invitations/{inv['id']}", headers=owner).status_code == 404


def test_invitations_isolated_between_apps_and_need_permission(client, owner, make_app):
    a, b = make_app(), make_app()
    inv = client.post(f"{BASE}/apps/{a}/invitations", headers=owner, json={"email": "c@x.vn", "role": "viewer"}).json()
    assert client.delete(f"{BASE}/apps/{b}/invitations/{inv['id']}", headers=owner).status_code == 404
    other = login(client, signup(client, org="Khac")[0])
    assert client.get(f"{BASE}/apps/{a}/invitations", headers=other).status_code == 404
    assert client.post(f"{BASE}/apps/{a}/invitations", headers=other, json={"email": "d@x.vn", "role": "viewer"}).status_code == 404


def test_service_api_invitations(client, owner, make_app):
    code = make_app()
    set_app(client, owner, code, signup_mode="invite")
    key = client.post(f"{BASE}/apps/{code}/keys", headers=owner, json={"name": "k"}).json()["key"]
    h = {"Authorization": f"Bearer {key}"}
    email = f"{uniq()}@x.vn"
    r = client.post(f"{BASE}/service/invitations", headers=h, json={"email": email, "role": "viewer"})
    assert r.status_code == 201, r.text
    assert [i["email"] for i in client.get(f"{BASE}/service/invitations", headers=h).json()] == [email]
    signup(client, code, email=email)
    assert app_roles(email, code) == ["viewer"]


def test_public_default_role_assigned_on_verify(client, owner, make_app):
    code = make_app()
    assert client.patch(f"{BASE}/apps/{code}", headers=owner, json={"default_role": "khong_co"}).status_code == 422
    a = set_app(client, owner, code, default_role="viewer")
    assert a["default_role"] == "viewer"
    email, _ = signup(client, code)
    assert app_roles(email, code) == ["viewer"]
    set_app(client, owner, code, default_role=None)  # bỏ cấu hình
    assert client.get(f"{BASE}/apps/{code}", headers=owner).json()["default_role"] is None
    email2, _ = signup(client, code)
    assert app_roles(email2, code) == []


def test_invitation_role_beats_default_role(client, owner, make_app):
    code = make_app()
    set_app(client, owner, code, default_role="viewer")
    email = f"{uniq()}@x.vn"
    client.post(f"{BASE}/apps/{code}/invitations", headers=owner, json={"email": email, "role": "admin"})
    signup(client, code, email=email)
    assert app_roles(email, code) == ["admin"]


def test_role_granted_when_email_proved_via_password_reset(client, owner, make_app):
    code = make_app()
    set_app(client, owner, code, default_role="operator")
    email, _ = signup(client, code, verify=False)
    client.post(f"{BASE}/auth/forgot-password", json={"app_code": code, "email": email})
    r = client.post(f"{BASE}/auth/reset-password", json={"app_code": code, "email": email, "code": last_code(email), "new_password": "password456"})
    assert r.status_code == 204
    assert app_roles(email, code) == ["operator"]


def test_changing_mode_does_not_touch_existing_users(client, owner, make_app):
    code = make_app()
    email, _ = signup(client, code)
    set_app(client, owner, code, signup_mode="closed")
    login(client, email, code)  # người cũ vẫn đăng nhập được
    set_app(client, owner, code, signup_mode="public")
    assert raw_signup(client, code, f"{uniq()}@x.vn").status_code == 201
