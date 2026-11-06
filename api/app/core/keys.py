"""Khoá ký RS256 lưu thành tệp trong JWT_KEY_DIR: current.pem (đang ký) và previous.pem (khoá cũ, chỉ để verify).
JWKS công khai cả hai. Xoay khoá: python -m app.core.keys rotate rồi khởi động lại API.
Giữ previous.pem ít nhất JWT_TTL_MINUTES để token cũ còn verify được."""

import hashlib
import json
import sys
from functools import cache
from pathlib import Path

import jwt
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from jwt.algorithms import RSAAlgorithm

from .config import settings

CURRENT, PREVIOUS = "current.pem", "previous.pem"


def _dir() -> Path:
    d = Path(settings.jwt_key_dir)
    d.mkdir(parents=True, exist_ok=True)
    return d


def _generate() -> bytes:
    key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    return key.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8, serialization.NoEncryption())


def _jwk(pem: bytes) -> dict:
    pub = serialization.load_pem_private_key(pem, None).public_key()
    jwk = json.loads(RSAAlgorithm.to_jwk(pub))
    jwk.update(kid=hashlib.sha256(jwk["n"].encode()).hexdigest()[:16], use="sig", alg="RS256")
    return jwk


@cache
def _load() -> dict:
    d = _dir()
    if not (d / CURRENT).exists():
        (d / CURRENT).write_bytes(_generate())
    pems = [(d / n).read_bytes() for n in (CURRENT, PREVIOUS) if (d / n).exists()]
    jwks = [_jwk(p) for p in pems]
    return {"signing": (jwks[0]["kid"], pems[0]), "public": {j["kid"]: j for j in jwks}}


def ensure_key() -> None:
    _load()


def rotate() -> None:
    d = _dir()
    if (d / CURRENT).exists():
        (d / CURRENT).replace(d / PREVIOUS)
    (d / CURRENT).write_bytes(_generate())
    _load.cache_clear()


def sign(payload: dict) -> str:
    kid, pem = _load()["signing"]
    return jwt.encode(payload, pem, algorithm="RS256", headers={"kid": kid})


def public_key(kid: str):
    jwk = _load()["public"].get(kid)
    return RSAAlgorithm.from_jwk(json.dumps(jwk)) if jwk else None


def jwks() -> dict:
    return {"keys": list(_load()["public"].values())}


if __name__ == "__main__":
    if sys.argv[1:] == ["rotate"]:
        rotate()
    print(json.dumps(jwks(), indent=2))
