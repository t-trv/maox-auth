import time

import jwt
from conftest import login, signup


def test_signup_login_me(client):
    email, out = signup(client, org="Công ty A")
    assert out["tenant_entity_id"]
    me = client.get("/api/v1/me", headers=login(client, email)).json()
    assert me["email"] == email and me["tenants"][0]["name"] == "Công ty A"


def test_duplicate_email_and_wrong_password(client):
    email, _ = signup(client)
    assert client.post("/api/v1/auth/signup", json={"email": email, "name": "A", "password": "password123", "password_confirm": "password123"}).status_code == 409
    r = client.post("/api/v1/auth/login", json={"login": email, "password": "sai-mat-khau"})
    assert r.status_code == 401


def test_token_verifiable_with_jwks(client):
    email, _ = signup(client)
    token = login(client, email)["Authorization"].split()[1]
    jwks = client.get("/.well-known/jwks.json").json()["keys"]
    kid = jwt.get_unverified_header(token)["kid"]
    key = jwt.PyJWK(next(k for k in jwks if k["kid"] == kid)).key
    claims = jwt.decode(token, key, algorithms=["RS256"], audience="maox_core", issuer="maox-auth")
    assert claims["email"] == email and claims["app"] == "maox_core"


def test_unauthenticated(client):
    assert client.get("/api/v1/me").status_code == 401
    assert client.get("/api/v1/me", headers={"Authorization": "Bearer abc"}).status_code == 401


def _login_rt(client, email):
    r = client.post("/api/v1/auth/login", json={"login": email, "password": "password123"}).json()
    return r["access_token"], r["refresh_token"]


def refresh(client, rt):
    return client.post("/api/v1/auth/refresh", json={"refresh_token": rt})


def test_refreshed_access_token_works(client):
    email, _ = signup(client)
    access, rt = _login_rt(client, email)
    new = refresh(client, rt).json()["access_token"]
    who = lambda t: client.get("/api/v1/me", headers={"Authorization": f"Bearer {t}"})
    assert who(new).status_code == 200 and who(new).json()["id"] == who(access).json()["id"]


def test_refresh_rotation_and_grace(client):
    email, _ = signup(client)
    _, rt1 = _login_rt(client, email)
    r2 = refresh(client, rt1)
    rt2 = r2.json()["refresh_token"]
    assert r2.status_code == 200 and rt2 != rt1
    assert refresh(client, rt1).json()["refresh_token"] == rt2  # trong ân hạn: cùng token mới
    assert refresh(client, rt2).status_code == 200


def test_refresh_reuse_after_grace_revokes_session(client, monkeypatch):
    from app.core.config import settings
    monkeypatch.setattr(settings, "refresh_grace_seconds", 0)
    email, _ = signup(client)
    access, rt1 = _login_rt(client, email)
    rt2 = refresh(client, rt1).json()["refresh_token"]
    time.sleep(0.05)
    assert refresh(client, rt1).status_code == 401  # dùng lại token cũ -> thu hồi cả phiên
    assert refresh(client, rt2).status_code == 401
    assert client.get("/api/v1/me", headers={"Authorization": f"Bearer {access}"}).status_code == 401


def test_logout_revokes_session(client):
    email, _ = signup(client)
    h = login(client, email)
    assert client.post("/api/v1/auth/logout", headers=h).status_code == 204
    assert client.get("/api/v1/me", headers=h).status_code == 401


def test_change_password_revokes_other_sessions(client):
    email, _ = signup(client)
    h1, h2 = login(client, email), login(client, email)
    r = client.post("/api/v1/me/password", headers=h1, json={"old_password": "password123", "new_password": "newpassword1"})
    assert r.status_code == 204
    assert client.get("/api/v1/me", headers=h1).status_code == 200
    assert client.get("/api/v1/me", headers=h2).status_code == 401
    assert client.post("/api/v1/me/password", headers=h1, json={"old_password": "x" * 8, "new_password": "newpassword2"}).status_code == 400


def test_key_rotation_keeps_old_tokens_valid(client):
    from app.core import keys
    email, _ = signup(client)
    h = login(client, email)
    keys.rotate()
    assert client.get("/api/v1/me", headers=h).status_code == 200
    assert len(client.get("/.well-known/jwks.json").json()["keys"]) >= 2
