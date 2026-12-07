"""/my: người dùng của app tự thao tác bằng access token (không cần API key)."""
from conftest import app_user, app_user_operator

M = "/api/v1/my"


def test_cay_long_nhau_va_chi_thay_phan_duoc_cap(client, owner, make_app):
    app = make_app()
    ha, _, _ = app_user_operator(client, owner, app)
    hb, _, bemail = app_user(client, app)
    # A tạo space gốc, space con, rồi space cháu
    root = client.post(f"{M}/entities", headers=ha, json={"type": "space", "name": "Gốc"}).json()["id"]
    con = client.post(f"{M}/entities", headers=ha, json={"type": "space", "name": "Con", "parent_id": root}).json()["id"]
    assert client.post(f"{M}/entities", headers=ha, json={"type": "space", "name": "Cháu", "parent_id": con}).status_code == 201
    assert len(client.get(f"{M}/entities", headers=ha).json()["items"]) == 3
    # B chưa được mời: không thấy gì, truy cập trực tiếp là 404
    assert client.get(f"{M}/entities", headers=hb).json()["items"] == []
    assert client.get(f"{M}/entities/{con}", headers=hb).status_code == 404
    assert client.post(f"{M}/entities", headers=hb, json={"type": "space", "name": "X", "parent_id": con}).status_code == 404
    # A mời B vào space con với vai trò viewer: B chỉ thấy con + cháu, xem được nhưng không sửa/xoá/mời (403)
    r = client.post(f"{M}/entities/{con}/members", headers=ha, json={"email": bemail, "role_code": "viewer"})
    assert r.status_code == 201 and r.json()["kind"] == "member"
    assert {i["name"] for i in client.get(f"{M}/entities", headers=hb).json()["items"]} == {"Con", "Cháu"}
    assert client.patch(f"{M}/entities/{con}", headers=hb, json={"name": "Đổi"}).status_code == 403
    assert client.delete(f"{M}/entities/{con}", headers=hb).status_code == 403
    assert client.post(f"{M}/entities/{con}/members", headers=hb, json={"email": "z@x.vn", "role_code": "viewer"}).status_code == 403
    # access: A thấy B được gán trực tiếp ở con
    acc = client.get(f"{M}/entities/{con}/access", headers=ha).json()
    assert any(a["who"] == bemail and a["role_code"] == "viewer" and not a["inherited"] for a in acc)


def test_moi_email_chua_co_tai_khoan_thanh_loi_moi_va_doi_vai_tro(client, owner, make_app):
    app = make_app()
    ha, _, _ = app_user_operator(client, owner, app)
    root = client.post(f"{M}/entities", headers=ha, json={"type": "space", "name": "Gốc"}).json()["id"]
    r = client.post(f"{M}/entities/{root}/members", headers=ha, json={"email": "chua.co@x.vn", "role_code": "viewer"})
    assert r.status_code == 201 and r.json()["kind"] == "invitation"
    acc = client.get(f"{M}/entities/{root}/access", headers=ha).json()
    inv = next(a for a in acc if a["kind"] == "invitation")
    assert client.patch(f"{M}/entities/{root}/members/{inv['id']}", headers=ha, json={"role_code": "operator"}).status_code == 204
    assert client.delete(f"{M}/entities/{root}/members/{inv['id']}", headers=ha).status_code == 204


def test_loai_tai_nguyen_va_vai_tro_cua_app(client, owner, make_app):
    app = make_app()
    ha, _, _ = app_user(client, app)
    assert "space" in {t["code"] for t in client.get(f"{M}/resource-types", headers=ha).json()}
    assert "viewer" in {r["code"] for r in client.get(f"{M}/roles", headers=ha).json()}
    assert client.get(f"{M}/entities").status_code == 401


def test_core_gan_vai_tro_toan_ung_dung(client, owner, make_app):
    app = make_app()
    ha, uid, _ = app_user_operator(client, owner, app)
    hb, bid, _ = app_user(client, app)
    root = client.post(f"{M}/entities", headers=ha, json={"type": "space", "name": "Gốc"}).json()["id"]
    assert client.get(f"{M}/entities", headers=hb).json()["items"] == []
    U = f"/api/v1/apps/{app}/users"
    assert client.put(f"{U}/{bid}/role", headers=owner, json={"role_code": "viewer"}).status_code == 204
    assert next(u for u in client.get(U, headers=owner).json() if u["id"] == bid)["roles"] == ["viewer"]
    items = client.get(f"{M}/entities", headers=hb).json()["items"]  # viewer toàn app: thấy gốc, không sửa được
    assert [i["id"] for i in items] == [root] and not items[0]["caps"]["update"]
    acc = client.get(f"{M}/entities/{root}/access", headers=ha).json()  # vai trò toàn app hiện trong danh sách, ở dạng kế thừa
    assert any(a["user_id"] == bid and a["inherited"] and a["source_id"] is None for a in acc)
    assert client.put(f"{U}/{bid}/role", headers=owner, json={"role_code": "nope"}).status_code == 422
    assert client.put(f"{U}/{bid}/role", headers=owner, json={"role_code": None}).status_code == 204
    assert client.get(f"{M}/entities", headers=hb).json()["items"] == []


def test_tao_loai_o_core_tu_co_quyen_va_tao_duoc_trong_space(client, owner, make_app):
    app = make_app()
    r = client.post(f"/api/v1/apps/{app}/types", headers=owner, json={"code": "bill", "name": "Hoá đơn", "allowed_parent_types": ["space"]})
    assert r.status_code == 201
    perms = {p["code"] for p in client.get(f"/api/v1/apps/{app}/permissions", headers=owner).json()}
    assert {"bill:view", "bill:create", "bill:update", "bill:delete"} <= perms
    ha, _, _ = app_user_operator(client, owner, app)
    root = client.post(f"{M}/entities", headers=ha, json={"type": "space", "name": "Gốc"}).json()["id"]
    tree = client.get(f"{M}/entities", headers=ha).json()["items"]
    assert "bill" in next(i for i in tree if i["id"] == root)["creatable"]
    assert client.post(f"{M}/entities", headers=ha, json={"type": "bill", "name": "HĐ 1", "parent_id": root}).status_code == 201
    hb, _, bemail = app_user(client, app)
    client.post(f"{M}/entities/{root}/members", headers=ha, json={"email": bemail, "role_code": "viewer"})
    assert "bill" not in next(i for i in client.get(f"{M}/entities", headers=hb).json()["items"] if i["id"] == root)["creatable"]
