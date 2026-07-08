"""
Verifies JWTs issued by the Auth Service.

This service never sees the private key -- it fetches the public key
from Auth Service once at startup and uses it only to verify
signatures. It cannot mint new valid tokens itself.
"""
import httpx
from fastapi import HTTPException, Header
from jose import jwt, JWTError

AUTH_SERVICE_URL = "http://127.0.0.1:8001"
ALGORITHM = "RS256"

_public_key_cache: str | None = None


def get_public_key() -> str:
    global _public_key_cache
    if _public_key_cache is None:
        resp = httpx.get(f"{AUTH_SERVICE_URL}/public-key", timeout=5.0)
        resp.raise_for_status()
        _public_key_cache = resp.text
    return _public_key_cache


def get_current_user(authorization: str | None = Header(default=None)) -> str:
    """FastAPI dependency: extracts and verifies the bearer token, returns the username."""
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Missing or malformed Authorization header")
    token = authorization.removeprefix("Bearer ")
    try:
        payload = jwt.decode(token, get_public_key(), algorithms=[ALGORITHM])
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid or expired token")
    username = payload.get("sub")
    if not username:
        raise HTTPException(status_code=401, detail="Token missing subject")
    return username
