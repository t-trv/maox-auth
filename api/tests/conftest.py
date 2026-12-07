import os
import tempfile
import uuid

import psycopg
import pytest

ADMIN_URL = os.getenv("TEST_ADMIN_URL", "postgresql://maox:maox@localhost:5436/postgres")
TEST_DB = "maox_test"
os.environ["API_DATABASE_URL"] = ADMIN_URL.rsplit("/", 1)[0] + "/" + TEST_DB
os.environ["API_JWT_KEY_DIR"] = tempfile.mkdtemp(prefix="maox_keys_")

from fastapi.testclient import TestClient  # noqa: E402

from app.main import app  # noqa: E402


@pytest.fixture(scope="session")
def client():
    with psycopg.connect(ADMIN_URL, autocommit=True) as c:
        c.execute(f"DROP DATABASE IF EXISTS {TEST_DB} WITH (FORCE)")
        c.execute(f"CREATE DATABASE {TEST_DB}")
    with TestClient(app) as cl:
        yield cl


MAILS: list[tuple[str, str, str]] = []  # (to, subject, text) các mail đã "gửi"


@pytest.fixture(autouse=True)
def fake_mail(monkeypatch):
    MAILS.clear()
    monkeypatch.setattr("app.core.mail.send", lambda to, subject, text, html=None: MAILS.append((to, subject, text)))


def last_code(email) -> str:
    """Mã OTP trong mail gần nhất gửi tới email."""
    return next(t for to, _, t in reversed(MAILS) if to == email).split(":")[1].split()[0]


def uniq(prefix="t") -> str:
    return f"{prefix}{uuid.uuid4().hex[:8]}"


def login(client, email, app_code="maox_core", password="password123"):
    r = client.post("/api/v1/auth/login", json={"app_code": app_code, "login": email, "password": password})
    assert r.status_code == 200, r.text
    return {"Authorization": f"Bearer {r.json()['access_token']}"}


def signup(client, app_code="maox_core", verify=True, **kw):
    email = kw.pop("email", f"{uniq()}@x.vn")
    r = client.post("/api/v1/auth/signup", json={"app_code": app_code, "email": email, "password": "password123", "password_confirm": "password123", "name": "Người Thử", **kw})
    assert r.status_code == 201, r.text
    if verify:
        v = client.post("/api/v1/auth/verify-email", json={"app_code": app_code, "email": email, "code": last_code(email)})
        assert v.status_code == 204, v.text
    return email, r.json()


@pytest.fixture
def owner(client):
    """Chủ tổ chức Core: (headers, user_id)."""
    email, out = signup(client, org="Org")
    h = login(client, email)
    return h


@pytest.fixture
def make_app(client, owner):
    """Tạo app mới dưới tổ chức của `owner`, trả về code."""
    def _make(**kw):
        code = uniq("app_")
        r = client.post("/api/v1/apps", headers=owner, json={"code": code, "name": code, **kw})
        assert r.status_code == 201, r.text
        return code
    return _make


@pytest.fixture
def api_key(client, owner, make_app):
    """(app_code, headers dùng API key)"""
    code = make_app()
    r = client.post(f"/api/v1/apps/{code}/keys", headers=owner, json={"name": "k"})
    return code, {"Authorization": f"Bearer {r.json()['key']}"}


def app_user(client, app_code):
    """Đăng ký + đăng nhập một user trong app, trả (headers, user_id, email)."""
    email, out = signup(client, app_code)
    h = login(client, email, app_code)
    return h, out["user_id"], email


def app_user_operator(client, owner, app_code):
    """Như `app_user`, rồi cấp vai trò `operator` toàn app cho người đó (người đăng ký mới không có vai trò nào, nên chưa tạo được tài nguyên gốc)."""
    h, uid, email = app_user(client, app_code)
    assert client.put(f"/api/v1/apps/{app_code}/users/{uid}/role", headers=owner, json={"role_code": "operator"}).status_code == 204
    return h, uid, email


def svc(client, owner, app_code):
    """Header API key mới của một app."""
    r = client.post(f"/api/v1/apps/{app_code}/keys", headers=owner, json={"name": "k"})
    return {"Authorization": f"Bearer {r.json()['key']}"}


def mk(client, key, name, owner_id=None, parent=None, type_="space"):
    """Tạo entity qua service API, trả id."""
    r = client.post("/api/v1/service/entities", headers=key, json={"type": type_, "name": name, "parent_id": parent, "owner_user_id": owner_id})
    assert r.status_code == 201, r.text
    return r.json()["id"]


def visible(client, key, user_id, action="space:view", type_="space"):
    return client.post("/api/v1/service/accessible", headers=key, json={"user_id": user_id, "action": action, "type": type_}).json()["entity_ids"]
