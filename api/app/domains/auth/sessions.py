"""Access token (JWT) và phiên đăng nhập = chuỗi refresh token xoay vòng. Không commit: router commit."""

import base64
import hashlib
import hmac
import secrets
from datetime import datetime, timedelta, timezone

from psycopg import Connection

from ...core import keys
from ...core.auth import sha256
from ...core.config import settings
from ...core.exceptions import AppError, Forbidden, Unauthorized
from ..events.service import audit

REFRESH_PREFIX = "mrt_"
SESSION_ENDED = ("SESSION_ENDED", "Phiên đăng nhập đã kết thúc. Vui lòng đăng nhập lại.")


def access_ttl(app_ttl: int | None) -> int:
    return min(app_ttl, settings.jwt_ttl_minutes) if app_ttl else settings.jwt_ttl_minutes


def _derive(old: str, salt: str) -> str:
    """Token kế tiếp = HMAC(salt, token cũ). salt chỉ nằm trong DB: 2 request refresh cùng lúc nhận đúng một token."""
    mac = hmac.new(bytes.fromhex(salt), old.encode(), hashlib.sha256).digest()
    return REFRESH_PREFIX + base64.urlsafe_b64encode(mac).rstrip(b"=").decode()


def token_pair(u: dict, app_code: str, sid: str, refresh: str, must_change: bool = False) -> dict:
    """Access token (ký RS256) + refresh token, đúng dạng TokenOut. `u` cần: id, email, username, access_ttl_minutes."""
    ttl = access_ttl(u["access_ttl_minutes"])
    now = datetime.now(timezone.utc)
    payload = {"iss": settings.jwt_issuer, "aud": app_code, "sub": str(u["id"]), "app": app_code, "sid": sid,
               "iat": now, "exp": now + timedelta(minutes=ttl), **{k: u[k] for k in ("email", "username") if u.get(k)}}
    return {"access_token": keys.sign(payload), "expires_in": ttl * 60, "refresh_token": refresh, "must_change_password": must_change}


def start_session(db: Connection, user_id) -> tuple[str, str]:
    """(session id, refresh token đầu tiên)."""
    token = REFRESH_PREFIX + secrets.token_urlsafe(32)
    row = db.execute(
        """INSERT INTO user_sessions (user_id, token_hash, expires_at, absolute_expires_at)
           VALUES (%s, %s, now() + make_interval(days => %s), now() + make_interval(days => %s)) RETURNING id""",
        (user_id, sha256(token), settings.refresh_ttl_days, settings.refresh_max_days)).fetchone()
    return str(row["id"]), token


def rotate(db: Connection, rt: str) -> tuple[dict | None, str | None, AppError | None]:
    """Đổi refresh token lấy token mới; token cũ bị thay (xoay vòng). Token vừa bị thay vẫn dùng được trong
    REFRESH_GRACE_SECONDS và nhận đúng token mới (2 tab refresh cùng lúc). Dùng lại token cũ SAU ân hạn = nghi bị lộ
    -> thu hồi cả phiên. Trả (session, token mới, lỗi); router commit rồi mới raise lỗi để việc thu hồi được lưu."""
    h = sha256(rt)
    # FOR UPDATE: 2 request cùng token -> request sau chờ rồi thấy token ở prev_token_hash (nhánh ân hạn)
    s = db.execute(
        """SELECT s.id, s.user_id, s.token_hash, s.rotation_salt,
                  s.rotated_at > now() - make_interval(secs => %s) AS in_grace,
                  s.revoked_at IS NULL AND s.expires_at > now() AND s.absolute_expires_at > now() AS alive,
                  u.app_id, u.email, u.username, u.status, a.code AS app_code, a.status AS app_status, a.access_ttl_minutes
           FROM user_sessions s JOIN users u ON u.id = s.user_id JOIN apps a ON a.id = u.app_id
           WHERE s.token_hash = %s OR s.prev_token_hash = %s FOR UPDATE OF s""",
        (settings.refresh_grace_seconds, h, h)).fetchone()
    if not s or not s["alive"] or s["status"] != "active":
        return None, None, Unauthorized(*SESSION_ENDED)
    if s["app_status"] != "active":
        return None, None, Forbidden("APP_PAUSED", "Ứng dụng đang tạm dừng")
    if s["token_hash"] == h:  # token hiện tại -> xoay vòng, kéo dài phiên (không quá trần tuyệt đối)
        salt = secrets.token_hex(32)
        new = _derive(rt, salt)
        db.execute(
            """UPDATE user_sessions SET prev_token_hash = token_hash, token_hash = %s, rotation_salt = %s, rotated_at = now(),
                      expires_at = LEAST(now() + make_interval(days => %s), absolute_expires_at)
               WHERE id = %s""", (sha256(new), salt, settings.refresh_ttl_days, s["id"]))
        return s, new, None
    if s["in_grace"] and sha256(new := _derive(rt, s["rotation_salt"])) == s["token_hash"]:
        return s, new, None  # token vừa bị thay: trả lại đúng token mới đã cấp
    db.execute("UPDATE user_sessions SET revoked_at = now() WHERE id = %s", (s["id"],))
    audit(db, s["app_id"], s["user_id"], "session.refresh_reuse", "user_session", s["id"])
    return None, None, Unauthorized(*SESSION_ENDED)


def revoke(db: Connection, sid: str | None, rt: str | None) -> None:
    if sid:
        db.execute("UPDATE user_sessions SET revoked_at = now() WHERE id = %s", (sid,))
    if rt:
        db.execute("UPDATE user_sessions SET revoked_at = now() WHERE token_hash = %s", (sha256(rt),))
