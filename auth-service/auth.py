"""
JWT issuing and password hashing helpers.

Signing uses RS256 (asymmetric): this service holds the private key
and signs tokens; any other service can verify a token using only the
public key (see public_key.pem), without ever holding a secret that
could itself mint valid logins. That's the key security property that
makes this safe to call "distributed" rather than just "modular."
"""
from datetime import datetime, timedelta, timezone
from pathlib import Path

import bcrypt
from jose import jwt

PRIVATE_KEY = (Path(__file__).parent / "private_key.pem").read_text()
ALGORITHM = "RS256"
TOKEN_EXPIRE_MINUTES = 60


def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def verify_password(password: str, password_hash: str) -> bool:
    return bcrypt.checkpw(password.encode("utf-8"), password_hash.encode("utf-8"))


def create_access_token(username: str) -> str:
    expire = datetime.now(timezone.utc) + timedelta(minutes=TOKEN_EXPIRE_MINUTES)
    payload = {"sub": username, "exp": expire}
    return jwt.encode(payload, PRIVATE_KEY, algorithm=ALGORITHM)
