"""Manifest do app service nộp: tạo/cập nhật idempotent, không ghi đè mục có sẵn, dùng được ngay với check."""
from conftest import app_user, mk, svc

MANIFEST = {
    "version": 1,
    "resource_types": [{"code": "product", "name": "Sản phẩm", "parents": ["space"], "attr_schema": [{"key": "price", "label": "Giá"}]}],
    "permissions": [{"type": "product", "action": a, "name": a} for a in ("view", "create", "update")],
    "roles": [{"code": "cashier", "name": "Thu ngân", "level": 2, "permissions": ["space:view", "product:view"]}],
}


def put(client, key, body):
    return client.put("/api/v1/service/manifest", headers=key, json=body)


def test_apply_is_idempotent_and_usable(client, owner, make_app):
    app = make_app()
    key = svc(client, owner, app)
    first = put(client, key, MANIFEST).json()
    assert set(first["created"]) == {"type:product", "permission:product:view", "permission:product:create",
                                     "permission:product:update", "role:cashier"}
    assert first["applied"] and first["version"] == 1
    again = put(client, key, MANIFEST).json()  # cùng version: bỏ qua, không đổi gì
    assert not again["applied"] and again["version"] == 1 and again["created"] == [] and again["updated"] == []
    bumped = put(client, key, {**MANIFEST, "version": 2}).json()
    assert bumped["applied"] and bumped["created"] == [] and len(bumped["updated"]) == 5
    assert not put(client, key, {**MANIFEST, "version": 1}).json()["applied"]  # version thấp hơn
    # admin tự có quyền mới; vai trò manifest dùng được để phân quyền
    _, uid, _ = app_user(client, app)
    store = mk(client, key, "Minh Anh", uid)
    item = mk(client, key, "Áo", uid, parent=store, type_="product")
    chk = lambda a, e: client.post("/api/v1/service/check", headers=key, json={"user_id": uid, "action": a, "entity_id": e}).json()["allowed"]
    assert chk("product:update", item)
    audit = client.get(f"/api/v1/apps/{app}/audit", headers=owner).json()
    assert any(a["action"] == "manifest.apply" for a in audit)


def test_manifest_permission_description(client, owner, make_app):
    app = make_app()
    key = svc(client, owner, app)
    body = {**MANIFEST, "permissions": [{"type": "product", "action": "view", "name": "Xem", "description": "Xem sản phẩm"}]}
    put(client, key, body)
    perms = {p["code"]: p for p in client.get(f"/api/v1/apps/{app}/permissions", headers=owner).json()}
    assert perms["product:view"]["description"] == "Xem sản phẩm"
    body["permissions"][0]["description"] = None
    put(client, key, {**body, "version": 2})
    perms = {p["code"]: p for p in client.get(f"/api/v1/apps/{app}/permissions", headers=owner).json()}
    assert perms["product:view"]["description"] is None


def test_clash_is_skipped_and_state_is_readable(client, owner, make_app):
    app = make_app()
    key = svc(client, owner, app)
    body = {"version": 1, "resource_types": [{"code": "space", "name": "x"}], "roles": [{"code": "admin", "name": "x", "level": 1}]}
    out = put(client, key, body).json()  # trùng mục có sẵn: bỏ qua, không lỗi, không ghi đè
    assert out["skipped"] == ["type:space", "role:admin"] and out["created"] == []
    state = client.get(f"/api/v1/apps/{app}/manifest", headers=owner).json()
    assert state["version"] == 1 and state["body"]["roles"][0]["code"] == "admin" and state["result"]["skipped"] == out["skipped"]
    assert client.get(f"/api/v1/apps/{make_app()}/manifest", headers=owner).json()["version"] is None


def test_invalid_manifest_and_removal(client, owner, make_app):
    app = make_app()
    key = svc(client, owner, app)
    assert put(client, key, {"version": 1, "roles": [{"code": "r", "name": "r", "level": 1, "permissions": ["nope:x"]}]}).status_code == 422
    assert put(client, key, {"version": 1, "resource_types": [{"code": "t", "name": "t", "parents": ["ghost"]}]}).status_code == 422
    assert put(client, key, {"resource_types": []}).status_code == 422  # thiếu version
    assert put(client, key, {"version": 0}).status_code == 422 and put(client, key, {"version": 100000}).status_code == 422
    put(client, key, MANIFEST)
    # bỏ mục khỏi manifest: loại -> archived, quyền/vai trò -> xoá
    out = put(client, key, {"version": 2}).json()
    assert out["archived"] == ["type:product"] and "role:cashier" in out["removed"] and len(out["removed"]) == 4


def test_managed_items_are_read_only_in_core(client, owner, make_app):
    app = make_app()
    put(client, svc(client, owner, app), MANIFEST)
    base = f"/api/v1/apps/{app}"
    assert client.delete(f"{base}/types/product", headers=owner).status_code == 409
    assert client.delete(f"{base}/roles/cashier", headers=owner).status_code == 409
    assert client.put(f"{base}/roles/cashier/permissions", headers=owner, json={"permissions": []}).status_code == 409
    assert client.delete(f"{base}/permissions/product:view", headers=owner).status_code == 409


def test_role_in_use_is_kept(client, owner, make_app):
    app = make_app()
    key = svc(client, owner, app)
    put(client, key, MANIFEST)
    _, uid, _ = app_user(client, app)
    store = mk(client, key, "S", uid)
    import psycopg

    from app.core.config import settings
    with psycopg.connect(settings.database_url) as c:
        c.execute("""INSERT INTO role_assignments (app_id, user_id, role_id, entity_id)
                     SELECT a.id, %s, r.id, %s FROM apps a JOIN roles r ON r.app_id = a.id WHERE a.code = %s AND r.code = 'cashier'""",
                  (uid, store, app))
    assert "role:cashier" in put(client, key, {"version": 2}).json()["kept"]


def test_manifest_type_cannot_be_edited_by_hand(client, owner, make_app):
    app = make_app()
    put(client, svc(client, owner, app), MANIFEST)
    url = f"/api/v1/apps/{app}/types/product"
    assert client.patch(url, headers=owner, json={"name": "Đổi tên"}).status_code == 409
    assert client.patch(url, headers=owner, json={"archived": True}).status_code == 200  # ngừng dùng thì được
    assert client.delete(url, headers=owner).status_code == 409
    custom = client.post(f"/api/v1/apps/{app}/types", headers=owner, json={"code": "tay", "name": "Tạo tay"}).json()
    assert custom["source"] == "custom"
    assert client.patch(f"/api/v1/apps/{app}/types/tay", headers=owner, json={"name": "Sửa được"}).status_code == 200


def test_role_level_required_and_stored(client, owner, make_app):
    app = make_app()
    key = svc(client, owner, app)
    no_level = {"version": 1, "roles": [{"code": "r", "name": "r"}]}
    assert put(client, key, no_level).status_code == 422  # level bắt buộc
    assert put(client, key, {"version": 1, "roles": [{"code": "r", "name": "r", "level": 30}]}).status_code == 200
    roles = {r["code"]: r for r in client.get(f"/api/v1/apps/{app}/roles", headers=owner).json()}
    assert roles["r"]["level"] == 30 and (roles["viewer"]["level"], roles["operator"]["level"], roles["admin"]["level"]) == (0, 50, 100)
    assert put(client, key, {"version": 2, "roles": [{"code": "r", "name": "r", "level": 40}]}).status_code == 200
    assert next(r for r in client.get(f"/api/v1/apps/{app}/roles", headers=owner).json() if r["code"] == "r")["level"] == 40
    # web Core không sửa tay vai trò manifest
    assert client.put(f"/api/v1/apps/{app}/roles/r/permissions", headers=owner, json={"permissions": []}).status_code == 409



def test_forgot_to_bump_version_is_reported_and_logged(client, owner, make_app, caplog):
    """C1: cùng version nhưng nội dung khác -> báo rõ trong kết quả, ghi log và nhật ký; cùng nội dung thì im lặng."""
    app = make_app()
    key = svc(client, owner, app)
    put(client, key, MANIFEST)
    same = put(client, key, MANIFEST).json()
    assert not same["applied"] and same["reason"] == "VERSION_NOT_HIGHER" and same["content_changed"] is False
    edited = {**MANIFEST, "permissions": MANIFEST["permissions"][:2]}
    with caplog.at_level("WARNING", logger="maox.manifest"):
        out = put(client, key, edited).json()
    assert not out["applied"] and out["content_changed"] is True and "Hãy tăng version" in caplog.text
    audit = client.get(f"/api/v1/apps/{app}/audit", headers=owner).json()
    assert sum(a["action"] == "manifest.skip" for a in audit) == 1


def test_dry_run_changes_nothing(client, owner, make_app):
    """C2: chạy thử cho biết sẽ tạo / xoá gì nhưng không ghi gì, kể cả khi version chưa tăng."""
    app = make_app()
    key = svc(client, owner, app)
    put(client, key, MANIFEST)
    smaller = {**MANIFEST, "version": 2, "permissions": MANIFEST["permissions"][:1], "roles": []}
    r = client.put("/api/v1/service/manifest?dry_run=true", headers=key, json=smaller).json()
    assert r["dry_run"] and not r["applied"] and "role:cashier" in r["removed"] and "permission:product:create" in r["removed"]
    perms = {p["code"] for p in client.get(f"/api/v1/apps/{app}/permissions", headers=owner).json()}
    assert "product:create" in perms  # chưa xoá thật
    state = client.get(f"/api/v1/apps/{app}/manifest", headers=owner).json()
    assert state["version"] == 1
    assert client.put("/api/v1/service/manifest?dry_run=true", headers=key, json={**MANIFEST, "version": 1}).json()["reason"] == "VERSION_NOT_HIGHER"


def test_history_keeps_every_applied_version(client, owner, make_app):
    """C4: mỗi bản áp dụng thành công được giữ lại, xem lại được nội dung."""
    app = make_app()
    key = svc(client, owner, app)
    put(client, key, MANIFEST)
    put(client, key, {**MANIFEST, "version": 2, "roles": []})
    put(client, key, {**MANIFEST, "version": 2})  # bị bỏ qua: không thêm bản
    items = client.get(f"/api/v1/apps/{app}/manifest/history", headers=owner).json()
    assert [i["version"] for i in items] == [2, 1]
    old = client.get(f"/api/v1/apps/{app}/manifest/history/1", headers=owner).json()
    assert old["body"]["roles"][0]["code"] == "cashier" and "role:cashier" in old["result"]["created"]
    assert client.get(f"/api/v1/apps/{app}/manifest/history/9", headers=owner).status_code == 404
