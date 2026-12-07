"""Hàm SQL rbac_check / list_accessible + chính sách, qua API service."""
from datetime import datetime, timezone

import psycopg
import pytest
from conftest import app_user

from app.core.config import settings


def mk(client, key, type_, name, parent=None, owner=None):
    r = client.post("/api/v1/service/entities", headers=key,
                    json={"type": type_, "name": name, "parent_id": parent, "owner_user_id": owner})
    assert r.status_code == 201, r.text
    return r.json()["id"]


def check(client, key, user, action, entity=None, ctx=None):
    r = client.post("/api/v1/service/check", headers=key, json={"user_id": user, "action": action, "entity_id": entity, "context": ctx})
    assert r.status_code == 200, r.text
    return r.json()["allowed"]


def listing(client, key, user, action, type_=None):
    return set(client.post("/api/v1/service/accessible", headers=key, json={"user_id": user, "action": action, "type": type_}).json()["entity_ids"])


def grant(owner, client, app, user_id, role, entity=None):
    """Gán qua SQL trực tiếp (vai trò theo user/entity cụ thể)."""
    with psycopg.connect(settings.database_url) as c:
        c.execute("""INSERT INTO role_assignments (app_id, user_id, role_id, entity_id)
                     SELECT a.id, %s, r.id, %s FROM apps a JOIN roles r ON r.app_id = a.id WHERE a.code = %s AND r.code = %s""",
                  (user_id, entity, app, role))


@pytest.fixture
def world(client, api_key):
    """root(space) > child(space) > leaf(space); other(space) tách biệt. Một user chưa có quyền."""
    app, key = api_key
    _, uid, _ = app_user(client, app)
    root, other = mk(client, key, "space", "root"), mk(client, key, "space", "other")
    child = mk(client, key, "space", "child", root)
    leaf = mk(client, key, "space", "leaf", child)
    return dict(app=app, key=key, uid=uid, root=root, child=child, leaf=leaf, other=other)


def test_no_role_no_access(client, world):
    w = world
    assert not check(client, w["key"], w["uid"], "space:view", w["root"])
    assert listing(client, w["key"], w["uid"], "space:view") == set()


def test_role_on_node_inherits_down_not_up_or_sideways(client, world):
    w = world
    grant(None, client, w["app"], w["uid"], "viewer", w["child"])
    assert check(client, w["key"], w["uid"], "space:view", w["child"])
    assert check(client, w["key"], w["uid"], "space:view", w["leaf"])
    assert not check(client, w["key"], w["uid"], "space:view", w["root"])
    assert not check(client, w["key"], w["uid"], "space:view", w["other"])
    assert not check(client, w["key"], w["uid"], "space:delete", w["leaf"])  # viewer chỉ view
    assert listing(client, w["key"], w["uid"], "space:view") == {w["child"], w["leaf"]}


def test_app_wide_role(client, world):
    w = world
    grant(None, client, w["app"], w["uid"], "operator")
    assert check(client, w["key"], w["uid"], "space:create", w["other"])
    assert not check(client, w["key"], w["uid"], "space:delete", w["other"])
    assert listing(client, w["key"], w["uid"], "space:view") >= {w["root"], w["other"], w["leaf"]}


def test_inherit_false_blocks_inheritance(client, world):
    w = world
    grant(None, client, w["app"], w["uid"], "viewer", w["root"])
    with psycopg.connect(settings.database_url) as c:
        c.execute("UPDATE entities SET inherit = false WHERE id = %s", (w["child"],))
    assert check(client, w["key"], w["uid"], "space:view", w["root"])
    assert not check(client, w["key"], w["uid"], "space:view", w["child"])
    assert not check(client, w["key"], w["uid"], "space:view", w["leaf"])
    assert listing(client, w["key"], w["uid"], "space:view") == {w["root"]}


def test_expired_assignment_ignored(client, world):
    w = world
    grant(None, client, w["app"], w["uid"], "viewer", w["root"])
    with psycopg.connect(settings.database_url) as c:
        c.execute("UPDATE role_assignments SET expires_at = now() - interval '1 minute' WHERE user_id = %s", (w["uid"],))
    assert not check(client, w["key"], w["uid"], "space:view", w["root"])


def test_locked_user_denied_and_superuser_allowed(client, world):
    w = world
    with psycopg.connect(settings.database_url) as c:
        c.execute("UPDATE users SET is_superuser = true WHERE id = %s", (w["uid"],))
    assert check(client, w["key"], w["uid"], "space:delete", w["leaf"])
    with psycopg.connect(settings.database_url) as c:
        c.execute("UPDATE users SET status = 'locked' WHERE id = %s", (w["uid"],))
    assert not check(client, w["key"], w["uid"], "space:view", w["leaf"])


def policy(client, owner, app, **body):
    r = client.post(f"/api/v1/apps/{app}/policies", headers=owner, json={"name": "p", **body})
    assert r.status_code == 201, r.text
    return r.json()


def test_unconditional_deny_beats_superuser_and_cuts_subtree(client, owner, api_key, make_app):
    # api_key dùng owner khác -> tạo thế giới riêng với owner hiện tại
    app = make_app()
    key = {"Authorization": f"Bearer {client.post(f'/api/v1/apps/{app}/keys', headers=owner, json={'name': 'k'}).json()['key']}"}
    _, uid, _ = app_user(client, app)
    root = mk(client, key, "space", "root")
    child = mk(client, key, "space", "child", root)
    grant(None, client, app, uid, "admin", root)
    policy(client, owner, app, effect="deny", entity_id=child, user_id=uid)
    assert check(client, key, uid, "space:view", root)
    assert not check(client, key, uid, "space:view", child)
    assert listing(client, key, uid, "space:view") == {root}
    with psycopg.connect(settings.database_url) as c:
        c.execute("UPDATE users SET is_superuser = true WHERE id = %s", (uid,))
    assert not check(client, key, uid, "space:view", child)  # deny thắng cả superuser


def test_conditional_policies_use_context(client, owner, make_app):
    app = make_app()
    key = {"Authorization": f"Bearer {client.post(f'/api/v1/apps/{app}/keys', headers=owner, json={'name': 'k'}).json()['key']}"}
    _, uid, _ = app_user(client, app)
    root = mk(client, key, "space", "root")
    grant(None, client, app, uid, "viewer", root)
    # chỉ cho xem trong giờ hành chính, từ mạng nội bộ
    policy(client, owner, app, effect="allow", user_id=uid,
           condition={"all": [{"attr": "time", "op": "between", "value": ["08:00", "18:00"]},
                              {"attr": "ip", "op": "in", "value": ["10.0.0.0/8"]}]})
    def at(hour, ip):
        t = datetime(2026, 1, 5, hour - 7, 0, tzinfo=timezone.utc)  # 2026-01-05 là thứ Hai; Asia/Ho_Chi_Minh = UTC+7
        return {"time": t.isoformat(), "ip": ip}
    assert check(client, key, uid, "space:view", root, at(10, "10.1.2.3"))
    assert not check(client, key, uid, "space:view", root, at(22, "10.1.2.3"))   # ngoài giờ
    assert not check(client, key, uid, "space:view", root, at(10, "8.8.8.8"))    # sai IP
    assert not check(client, key, uid, "space:view", root, at(10, None))         # thiếu IP -> chặn
    r = client.post("/api/v1/service/accessible", headers=key, json={"user_id": uid, "action": "space:view", "context": at(22, "10.1.2.3")})
    assert r.json()["entity_ids"] == []
    r = client.post("/api/v1/service/check/batch", headers=key, json={"user_id": uid, "context": at(10, "10.1.2.3"),
                                                              "checks": [{"action": "space:view", "entity_id": root}, {"action": "space:delete", "entity_id": root}]})
    assert r.json()["results"] == [True, False]
