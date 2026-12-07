"""Kiểm quyền = vai trò + cây tài nguyên (hàm SQL rbac_check / list_accessible) rồi THU HẸP bằng chính sách (ABAC-lite).
Chính sách đánh giá hoàn toàn ở đây theo ngữ cảnh request: giờ, thứ (1 = Thứ 2 … 7 = CN), IP. Deny có điều kiện đúng thì chặn
(condition rỗng = luôn đúng); allow có điều kiện SAI thì chặn.
condition: {"all"|"any": [{"attr": "time"|"weekday"|"ip", "op": "between"|"not_between"|"in"|"not_in", "value": [...]}]}
Thiếu dữ liệu (không biết IP) -> điều kiện SAI: deny không áp, allow không thoả (= chặn)."""

import ipaddress
from datetime import datetime
from datetime import time as dtime
from zoneinfo import ZoneInfo

from psycopg import Connection

from ...core.config import settings
from ...core.exceptions import Forbidden


def make_ctx(ip: str | None = None, at: datetime | None = None) -> dict:
    tz = ZoneInfo(settings.policy_tz)
    return {"now": at.astimezone(tz) if at else datetime.now(tz), "ip": ip}


def _hm(s: str) -> dtime:
    h, m = str(s).split(":")
    return dtime(int(h), int(m))


def _rule(r: dict, ctx: dict) -> bool:
    attr, op, val = r.get("attr"), r.get("op"), r.get("value") or []
    now: datetime = ctx["now"]
    try:
        if attr == "time":
            a, b, t = _hm(val[0]), _hm(val[1]), now.time().replace(second=0, microsecond=0)
            inside = a <= t < b if a <= b else (t >= a or t < b)  # khoảng qua nửa đêm
            return inside if op == "between" else not inside
        if attr == "weekday":
            inside = now.isoweekday() in [int(x) for x in val]
            return inside if op == "in" else not inside
        if attr == "ip" and ctx.get("ip"):
            addr = ipaddress.ip_address(ctx["ip"])
            inside = any(addr in ipaddress.ip_network(n, strict=False) for n in val)
            return inside if op == "in" else not inside
    except (ValueError, IndexError):
        pass
    return False


def eval_condition(cond: dict, ctx: dict) -> bool:
    if not cond:
        return True
    if "all" in cond:
        return all(_rule(r, ctx) for r in cond["all"])
    if "any" in cond:
        return any(_rule(r, ctx) for r in cond["any"])
    return False


# Chính sách đang bật áp lên (user, quyền); lọc theo entity ở từng hàm gọi
CANDIDATES = """
    SELECT po.effect, po.condition, po.entity_id FROM policies po
    WHERE po.app_id = (SELECT app_id FROM users WHERE id = %(u)s) AND po.enabled
      AND (po.user_id IS NULL OR po.user_id = %(u)s)
      AND (po.role_id IS NULL OR EXISTS (SELECT 1 FROM role_assignments ra WHERE ra.user_id = %(u)s AND ra.role_id = po.role_id
                                         AND (ra.expires_at IS NULL OR ra.expires_at > now())))
      AND (cardinality(po.permissions) = 0 OR %(p)s = ANY(po.permissions))
"""


def _blocking(c: Connection, user_id, perm: str, ctx: dict) -> list[dict]:
    return [po for po in c.execute(CANDIDATES, {"u": user_id, "p": perm}).fetchall()
            if (po["effect"] == "deny") == eval_condition(po["condition"], ctx)]


def check(c: Connection, user_id, perm: str, entity_id=None, ctx: dict | None = None) -> bool:
    """rbac_check (vai trò + cây tài nguyên) rồi áp chính sách."""
    if not c.execute("SELECT rbac_check(%s, %s, %s) AS ok", (user_id, perm, entity_id)).fetchone()["ok"]:
        return False
    blocking = _blocking(c, user_id, perm, ctx or make_ctx())
    if not blocking:
        return True
    if entity_id is None:  # kiểm tra cấp app: chỉ chính sách toàn app mới chặn
        return all(po["entity_id"] is not None for po in blocking)
    scope = {r["entity_id"] for r in c.execute("SELECT entity_id FROM entity_scope(%s)", (entity_id,)).fetchall()}
    return not any(po["entity_id"] is None or po["entity_id"] in scope for po in blocking)


def list_accessible(c: Connection, user_id, perm: str, type_code: str | None = None, ctx: dict | None = None) -> list:
    """list_accessible (1 query) rồi loại cây con của các chính sách đang chặn (1 query nữa)."""
    ids = [r["entity_id"] for r in c.execute("SELECT entity_id FROM list_accessible(%s, %s, %s)",
                                             (user_id, perm, type_code)).fetchall()]
    blocking = _blocking(c, user_id, perm, ctx or make_ctx()) if ids else []
    if not blocking:
        return ids
    if any(po["entity_id"] is None for po in blocking):
        return []
    blocked = {r["id"] for r in c.execute(
        """WITH RECURSIVE d AS (
             SELECT id, app_id FROM entities WHERE id = ANY(%s::uuid[])
             UNION SELECT c.id, c.app_id FROM d JOIN entities c ON c.app_id = d.app_id AND c.parent_id = d.id WHERE c.inherit)
           SELECT id FROM d""", ([po["entity_id"] for po in blocking],)).fetchall()}
    return [i for i in ids if i not in blocked]


def require(c: Connection, user_id, perm: str, entity_id=None) -> None:
    if not check(c, user_id, perm, entity_id):
        raise Forbidden("FORBIDDEN", f"Bạn không có quyền {perm}")
