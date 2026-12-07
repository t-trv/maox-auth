"""Màn trình quản lý tài nguyên: /entities/visible, /entities/{id}/access, đổi vai trò, chống leo quyền."""
from conftest import app_user, mk, svc

MANIFEST = {
    "version": 1,
    "resource_types": [
        {"code": "folder", "name": "Thư mục", "is_container": True, "parents": ["space", "folder"]},
        {"code": "file", "name": "Tệp", "parents": ["space", "folder"]},
    ],
    "permissions": [{"type": t, "action": a, "name": f"{a} {t}"} for t in ("folder", "file") for a in ("view", "create", "update", "delete")],
    "roles": [
        {"code": "editor", "name": "Biên tập", "level": 3, "permissions": ["space:view", "folder:view", "file:view", "file:create", "file:update", "user:invite"]},
        {"code": "reader", "name": "Người xem", "level": 1, "permissions": ["space:view", "folder:view", "file:view"]},
        {"code": "file_editor", "name": "Sửa tệp", "level": 2, "permissions": ["file:view", "file:update"]},
    ],
}
V = "/api/v1/service/entities/visible"


def setup(client, owner, make_app):
    app = make_app()
    key = svc(client, owner, app)
    assert client.put("/api/v1/service/manifest", headers=key, json=MANIFEST).status_code == 200
    _, uid, email = app_user(client, app)
    root = mk(client, key, "Gốc", uid)
    folder = mk(client, key, "Thư mục A", uid, parent=root, type_="folder")
    f1 = mk(client, key, "a.txt", uid, parent=folder, type_="file")
    return app, key, uid, email, root, folder, f1


def vis(client, key, uid):
    return {i["id"]: i for i in client.post(V, headers=key, json={"user_id": uid}).json()["items"]}


def test_visible_owner_thay_het_kem_quyen(client, owner, make_app):
    app, key, uid, _, root, folder, f1 = setup(client, owner, make_app)
    client.put(f"/api/v1/apps/{app}/users/{uid}/role", headers=owner, json={"role_code": "operator"})  # tạo được ở gốc cần quyền space:create
    r = client.post(V, headers=key, json={"user_id": uid}).json()
    assert r["root_types"] == ["space"]  # folder phải nằm trong cha, chỉ space đặt được ở gốc
    items = {i["id"]: i for i in r["items"]}
    assert set(items) == {root, folder, f1}
    assert items[root]["caps"] == {"update": True, "delete": True, "invite": True}
    assert set(items[root]["creatable"]) == {"space", "folder", "file"} and items[f1]["creatable"] == []
    assert items[root]["owner"] and items[folder]["parent_id"] == root


def test_visible_theo_vai_tro_va_thua_ke(client, owner, make_app):
    app, key, uid, _, root, folder, f1 = setup(client, owner, make_app)
    _, rid, remail = app_user(client, app)
    _, eid, eemail = app_user(client, app)
    _, sid, semail = app_user(client, app)
    path = f"/api/v1/service/entities/{root}/members"
    for e, role in ((remail, "reader"), (eemail, "editor")):
        assert client.post(path, headers=key, json={"email": e, "role_code": role, "by_user_id": uid}).status_code == 201
    # reader: xem hết, không sửa/xoá/tạo/mời
    v = vis(client, key, rid)
    assert set(v) == {root, folder, f1}
    assert all(not any(i["caps"].values()) and i["creatable"] == [] for i in v.values())
    # editor: sửa được tệp, tạo tệp trong thư mục, mời được; không xoá, không sửa thư mục
    v = vis(client, key, eid)
    assert v[f1]["caps"] == {"update": True, "delete": False, "invite": True}
    assert v[folder]["caps"]["update"] is False and v[folder]["creatable"] == ["file"]
    # chỉ share đúng một tệp: không thấy cha, chỉ thấy tệp, chỉ sửa
    assert client.post(f"/api/v1/service/entities/{f1}/members", headers=key, json={"email": semail, "role_code": "file_editor", "by_user_id": uid}).status_code == 201
    v = vis(client, key, sid)
    assert list(v) == [f1] and v[f1]["caps"] == {"update": True, "delete": False, "invite": False}


def test_access_gom_truc_tiep_ke_thua_loi_moi(client, owner, make_app):
    app, key, uid, email, root, folder, f1 = setup(client, owner, make_app)
    _, _, aemail = app_user(client, app)
    client.post(f"/api/v1/service/entities/{root}/members", headers=key, json={"email": aemail, "role_code": "reader", "by_user_id": uid})
    client.post(f"/api/v1/service/entities/{f1}/members", headers=key, json={"email": "chua-co@x.vn", "role_code": "reader", "by_user_id": uid})
    rows = client.get(f"/api/v1/service/entities/{f1}/access", headers=key).json()
    by = {r["who"]: r for r in rows}
    assert by[email]["inherited"] and by[email]["is_owner"] and by[email]["source_name"] == "Gốc" and by[email]["role_code"] == "admin"
    assert by[aemail]["inherited"] and by[aemail]["role_code"] == "reader"
    assert by["chua-co@x.vn"]["kind"] == "invitation" and not by["chua-co@x.vn"]["inherited"]
    # chặn kế thừa: thư mục con đặt inherit=false thì không còn dòng kế thừa (cập nhật trực tiếp trong DB test)
    # (đã có test thừa kế ở test_rbac; ở đây chỉ kiểm danh sách không kéo người ngoài nhánh)
    rows = client.get(f"/api/v1/service/entities/{root}/access", headers=key).json()
    assert {r["who"] for r in rows} == {email, aemail} and not any(r["inherited"] for r in rows)


def test_doi_vai_tro(client, owner, make_app):
    app, key, uid, _, root, folder, f1 = setup(client, owner, make_app)
    _, aid, aemail = app_user(client, app)
    path = f"/api/v1/service/entities/{root}/members"
    client.post(path, headers=key, json={"email": aemail, "role_code": "reader", "by_user_id": uid})
    m = next(m for m in client.get(path, headers=key).json() if m["who"] == aemail)
    assert client.patch(f"{path}/{m['id']}", headers=key, json={"role_code": "editor", "by_user_id": uid}).status_code == 204
    assert vis(client, key, aid)[f1]["caps"]["update"] is True
    assert client.patch(f"{path}/{m['id']}", headers=key, json={"role_code": "nope", "by_user_id": uid}).status_code == 422
    assert client.patch(f"{path}/{uid}", headers=key, json={"role_code": "reader", "by_user_id": uid}).status_code == 404


def test_chong_leo_quyen_khi_moi(client, owner, make_app):
    app, key, uid, _, root, folder, f1 = setup(client, owner, make_app)
    _, eid, eemail = app_user(client, app)
    _, rid, remail = app_user(client, app)
    _, _, target = app_user(client, app)
    path = f"/api/v1/service/entities/{root}/members"
    client.post(path, headers=key, json={"email": eemail, "role_code": "editor", "by_user_id": uid})
    client.post(path, headers=key, json={"email": remail, "role_code": "reader", "by_user_id": uid})
    ask = lambda by, role: client.post(path, headers=key, json={"email": target, "role_code": role, "by_user_id": by})  # noqa: E731
    assert ask(rid, "reader").status_code == 403  # reader không có user:invite
    assert ask(eid, "reader").status_code == 201  # editor cấp vai trò thấp hơn: được
    r = ask(eid, "admin")  # admin có quyền xoá mà editor không có → leo quyền
    assert r.status_code == 403 and r.json()["detail"]["code"] == "ROLE_ESCALATION"
    assert ask(uid, "admin").status_code == 403  # admin (cấp 100) cũng không cấp được admin: ngang cấp


def test_cap_bac_vai_tro(client, owner, make_app):
    """Chỉ gán / đổi / gỡ được vai trò THẤP HƠN HẲN cấp của mình; kiểm cả vai trò mới lẫn vai trò hiện tại của người bị đổi."""
    app, key, uid, _, root, folder, f1 = setup(client, owner, make_app)  # uid: admin cấp 100 trên root
    _, eid, eemail = app_user(client, app)
    _, rid, remail = app_user(client, app)
    _, _, target = app_user(client, app)
    path = f"/api/v1/service/entities/{root}/members"
    add = lambda by, mail, role: client.post(path, headers=key, json={"email": mail, "role_code": role, "by_user_id": by})  # noqa: E731
    assert client.post(path, headers=key, json={"email": eemail, "role_code": "editor"}).status_code == 422  # thiếu by_user_id
    assert add(uid, eemail, "editor").status_code == 201 and add(uid, remail, "reader").status_code == 201
    code = lambda r: r.json()["detail"]["code"]  # noqa: E731
    assert code(add(eid, target, "editor")) == "ROLE_ESCALATION"  # editor gán editor: ngang cấp
    assert add(eid, target, "reader").status_code == 201  # editor gán reader: thấp hơn
    ids = {m["who"]: m["id"] for m in client.get(path, headers=key).json()}
    patch = lambda by, mid, role: client.patch(f"{path}/{mid}", headers=key, json={"role_code": role, "by_user_id": by})  # noqa: E731
    assert code(patch(eid, ids[remail], "editor")) == "ROLE_ESCALATION"  # nâng người khác lên ngang mình
    assert patch(eid, ids[target], "reader").status_code == 204  # reader -> reader: cả hai thấp hơn editor
    assert code(patch(eid, ids[eemail], "reader")) == "ROLE_ESCALATION"  # tự đổi vai trò của chính mình (cấp ngang): không
    delete = lambda by, mid: client.delete(f"{path}/{mid}", headers=key, params={"by_user_id": by})  # noqa: E731
    assert code(delete(eid, ids[eemail])) == "ROLE_ESCALATION"  # gỡ người ngang cấp
    assert delete(eid, ids[remail]).status_code == 204  # gỡ người thấp hơn
    assert delete(uid, ids[eemail]).status_code == 204  # admin gỡ editor

