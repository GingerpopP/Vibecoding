"""
JSON-file storage for registered users.

Passwords are never stored in plain text -- only the bcrypt hash.
"""
import json
from pathlib import Path
from typing import Optional

DATA_DIR = Path(__file__).parent / "data"
USERS_FILE = DATA_DIR / "users.json"


def _ensure_file():
    DATA_DIR.mkdir(exist_ok=True)
    if not USERS_FILE.exists():
        USERS_FILE.write_text("{}")


def _read() -> dict:
    _ensure_file()
    return json.loads(USERS_FILE.read_text())


def _write(data: dict):
    _ensure_file()
    USERS_FILE.write_text(json.dumps(data, indent=2))


def get_user(username: str) -> Optional[dict]:
    return _read().get(username)


def user_exists(username: str) -> bool:
    return username in _read()


def create_user(username: str, password_hash: str):
    users = _read()
    users[username] = {"username": username, "password_hash": password_hash}
    _write(users)
