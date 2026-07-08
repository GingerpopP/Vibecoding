"""
Auth Service -- handles registration, login, and exposes the public
key so other services can verify JWTs independently.

Run with:
    uvicorn main:app --reload --port 8001
"""
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import PlainTextResponse

import auth
import storage
from models import UserRegister, UserLogin, TokenResponse

app = FastAPI(title="Auth Service")

PUBLIC_KEY_PATH = Path(__file__).parent / "public_key.pem"


@app.post("/register", status_code=201)
def register(user: UserRegister):
    if storage.user_exists(user.username):
        raise HTTPException(status_code=409, detail="Username already taken")
    storage.create_user(user.username, auth.hash_password(user.password))
    return {"username": user.username}


@app.post("/login", response_model=TokenResponse)
def login(credentials: UserLogin):
    record = storage.get_user(credentials.username)
    if not record or not auth.verify_password(credentials.password, record["password_hash"]):
        raise HTTPException(status_code=401, detail="Invalid username or password")
    token = auth.create_access_token(credentials.username)
    return TokenResponse(access_token=token)


@app.get("/public-key", response_class=PlainTextResponse)
def public_key():
    """Other services fetch this to verify tokens themselves -- no shared secret needed."""
    return PUBLIC_KEY_PATH.read_text()


@app.get("/health")
def health():
    return {"status": "ok", "service": "auth-service"}
