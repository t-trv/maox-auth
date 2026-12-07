"""Đo tốc độ kiểm quyền trên cây lớn (B8). Không chạy cùng bộ test thường; chạy riêng:
    BENCH_NODES=10000 .venv/bin/python -m pytest tests/bench_tree.py -s
Cây: mỗi nút có 10 con, người dùng là admin ở nút gốc. In thời gian từng thao tác."""
import os
import random
import time

import psycopg
from conftest import ADMIN_URL, TEST_DB, app_user, mk, svc

NODES = int(os.getenv("BENCH_NODES", "10000"))


def grow(app_code: str, want: int) -> list[str]:
    """Thêm nút bằng SQL thẳng (nhanh), mỗi nút cha 10 con, trả id các nút ở tầng sâu nhất."""
    url = ADMIN_URL.rsplit("/", 1)[0] + "/" + TEST_DB
    with psycopg.connect(url, autocommit=True) as c:
        a = c.execute("SELECT id FROM apps WHERE code = %s", (app_code,)).fetchone()[0]
        t = c.execute("SELECT id FROM resource_types WHERE app_id = %s AND code = 'space'", (a,)).fetchone()[0]
        c.execute("UPDATE entities SET attrs = '{\"lvl\": \"0\"}' WHERE app_id = %s", (a,))
        total, lvl = 1, 0
        while total < want:
            n = c.execute("""INSERT INTO entities (app_id, type_id, parent_id, name, attrs)
                             SELECT %s, %s, p.id, 'n' || g, jsonb_build_object('lvl', %s::text) FROM entities p, generate_series(1, 10) g
                             WHERE p.app_id = %s AND p.attrs->>'lvl' = %s""", (a, t, lvl + 1, a, str(lvl))).rowcount
            total, lvl = total + n, lvl + 1
        c.execute("ANALYZE entities")
        return [str(r[0]) for r in c.execute("SELECT id FROM entities WHERE app_id = %s AND attrs->>'lvl' = %s", (a, str(lvl))).fetchall()]


def timed(label, fn):
    t = time.perf_counter()
    out = fn()
    print(f"  {label}: {(time.perf_counter() - t) * 1000:.0f} ms")
    return out


def test_bench(client, owner, make_app):
    app = make_app()
    key = svc(client, owner, app)
    _, uid, _ = app_user(client, app)
    mk(client, key, "Gốc", uid)
    deep = grow(app, NODES)
    n = client.post("/api/v1/service/accessible", headers=key, json={"user_id": uid, "action": "space:view", "type": "space"}).json()["entity_ids"]
    print(f"\n=== Cây {len(n)} nút, tầng sâu nhất {len(deep)} nút ===")
    post = lambda path, body: client.post(f"/api/v1/service/{path}", headers=key, json={"user_id": uid, **body})
    timed("check 1 nút sâu", lambda: post("check", {"action": "space:view", "entity_id": deep[0]}))
    timed("accessible (liệt kê mọi nút xem được)", lambda: post("accessible", {"action": "space:view", "type": "space"}))
    sample = random.sample(n, 100)
    timed("check/batch 100 nút", lambda: post("check/batch", {"checks": [{"action": "space:update", "entity_id": e} for e in sample]}))
    r = timed("visible (màn trình quản lý tài nguyên)", lambda: post("entities/visible", {}))
    print("  visible trả", r.status_code, len(r.json().get("items", [])), "nút")
