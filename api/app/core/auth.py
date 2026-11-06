"""Xác thực: access token (JWT RS256) -> claims, và API key của app service."""

import hashlib
import secrets
from typing import Annotated

import jwt
from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from . import keys
from .config import settings
from .db import Db, job_session
from .exceptions import Forbidden, Unauthorized

bearer = HTTPBearer(auto_error=False)
KEY_PREFIX = "mx_live_"


def sha256(s: str) -> str:
    return hashlib.sha256(s.encode()).hexdigest()


def decode(token: str) -> dict:
    try:
        kid = jwt.get_unverified_header(token).get("kid")
        pub = keys.public_key(kid) if kid else None
        if pub is None:
            raise jwt.InvalidTokenError("kid không hợp lệ")
        return jwt.decode(token, pub, algorithms=["RS256"], issuer=settings.jwt_issuer,
                          options={"verify_aud": False, "require": ["exp", "iat", "sub", "iss", "sid"]})
    except jwt.PyJWTError:
        raise Unauthorized("TOKEN_INVALID", "Token không hợp lệ hoặc đã hết hạn")


def current_user(db: Db, cred: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer)]) -> dict:
    """Claims của access token (+ app_id); kiểm tra phiên + tài khoản còn hiệu lực (khoá / đăng xuất từ xa có tác dụng ngay)."""
    if cred is None:
        raise Unauthorized("TOKEN_MISSING", "Thiếu token")
    claims = decode(cred.credentials)
    row = db.execute(
        """SELECT u.app_id FROM user_sessions s JOIN users u ON u.id = s.user_id
           WHERE s.id = %s AND s.user_id = %s AND s.revoked_at IS NULL AND s.expires_at > now() AND u.status = 'active'""",
        (claims["sid"], claims["sub"])).fetchone()
    if not row:
        raise Unauthorized("SESSION_ENDED", "Phiên đăng nhập đã kết thúc. Vui lòng đăng nhập lại.")
    return {**claims, "app_id": row["app_id"]}


def core_user(claims: Annotated[dict, Depends(current_user)]) -> dict:
    if claims["app"] != settings.core_app_code:
        raise Forbidden("CORE_ONLY", "Chỉ tài khoản Core (maox_core) mới dùng được chức năng này")
    return claims


def new_api_key() -> tuple[str, str, str]:
    """(key đầy đủ – chỉ trả một lần, prefix hiển thị, hash lưu DB)"""
    key = KEY_PREFIX + secrets.token_urlsafe(32)
    return key, key[:12], sha256(key)


def require_app_key(db: Db, cred: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer)]) -> dict:
    """App service gọi bằng 'Authorization: Bearer mx_live_…' -> {id, code, key_id}."""
    if not cred or not cred.credentials.startswith(KEY_PREFIX):
        raise Unauthorized("API_KEY_MISSING", "Thiếu API key của app (Authorization: Bearer mx_live_...)")
    k = db.execute(
        """SELECT a.id, a.code, a.status, k.id AS key_id FROM api_keys k JOIN apps a ON a.id = k.app_id
           WHERE k.key_hash = %s AND k.revoked_at IS NULL AND a.deleted_at IS NULL""", (sha256(cred.credentials),)).fetchone()
    if not k:
        raise Unauthorized("API_KEY_INVALID", "API key không hợp lệ hoặc đã bị thu hồi")
    if k["status"] != "active":
        raise Forbidden("APP_PAUSED", "Ứng dụng đang tạm dừng")
    with job_session() as c:  # ghi "dùng lần cuối" ở transaction riêng, không phụ thuộc commit của router
        c.execute("UPDATE api_keys SET last_used_at = now() WHERE id = %s", (k["key_id"],))
    return k
