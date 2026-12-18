import base64
import hashlib
import hmac
import json
import os
import time
from fastapi import Depends, Header, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.config import settings
from app.database import get_db
from app.models import User


def _b64url_encode(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode("ascii")


def _b64url_decode(data: str) -> bytes:
    padding = "=" * ((4 - len(data) % 4) % 4)
    return base64.urlsafe_b64decode(data + padding)


def hash_password(password: str) -> str:
    """Hash a password using scrypt with a random 16-byte salt (matches Node crypto.scryptSync)."""
    salt = os.urandom(16).hex()
    derived = hashlib.scrypt(password.encode("utf-8"), salt=salt.encode("utf-8"), n=16384, r=8, p=1, dklen=64)
    return f"{salt}:{derived.hex()}"


def verify_password(password: str, stored_hash: str | None) -> bool:
    if not stored_hash:
        return False
    if ":" not in stored_hash:
        return hmac.compare_digest(password, stored_hash)
    try:
        salt, expected_hex = stored_hash.split(":", 1)
        derived = hashlib.scrypt(
            password.encode("utf-8"),
            salt=salt.encode("utf-8"),
            n=16384,
            r=8,
            p=1,
            dklen=64,
        )
        expected = bytes.fromhex(expected_hex)
        return hmac.compare_digest(derived, expected)
    except Exception:
        return False


def sign_auth_token(user_id: str, email: str, ttl_seconds: int = 60 * 60 * 24 * 7) -> str:
    now = int(time.time())
    header = _b64url_encode(json.dumps({"alg": "HS256", "typ": "JWT"}, separators=(",", ":")).encode("utf-8"))
    payload = _b64url_encode(
        json.dumps({"sub": user_id, "email": email, "iat": now, "exp": now + ttl_seconds}, separators=(",", ":")).encode("utf-8")
    )
    sig = _b64url_encode(
        hmac.new(settings.JWT_SECRET.encode("utf-8"), f"{header}.{payload}".encode("utf-8"), hashlib.sha256).digest()
    )
    return f"{header}.{payload}.{sig}"


def verify_auth_token(token: str) -> dict | None:
    try:
        parts = token.split(".")
        if len(parts) != 3:
            return None
        header, payload, signature = parts
        expected_sig = _b64url_encode(
            hmac.new(
                settings.JWT_SECRET.encode("utf-8"),
                f"{header}.{payload}".encode("utf-8"),
                hashlib.sha256,
            ).digest()
        )
        if not hmac.compare_digest(signature, expected_sig):
            return None
        decoded = json.loads(_b64url_decode(payload).decode("utf-8"))
        if not decoded.get("sub") or not decoded.get("exp") or decoded["exp"] < int(time.time()):
            return None
        return decoded
    except Exception:
        return None


def _resolve_user(authorization: str | None, db: Session, allow_demo_fallback: bool) -> User:
    if authorization and authorization.startswith("Bearer "):
        token = authorization[7:].strip()
        payload = verify_auth_token(token)
        if not payload:
            raise HTTPException(
                status_code=401,
                detail={"code": "UNAUTHORIZED", "message": "Authentication required. Please log in with a valid token."},
            )
        user = db.scalar(select(User).where(User.id == payload["sub"]))
        if not user:
            raise HTTPException(
                status_code=401,
                detail={"code": "UNAUTHORIZED", "message": "Authentication required. Please log in with a valid token."},
            )
        return user

    if not allow_demo_fallback:
        raise HTTPException(
            status_code=401,
            detail={"code": "UNAUTHORIZED", "message": "Authentication required. Please log in with a valid token."},
        )

    demo_user = db.scalar(select(User).where(User.email == "demo@bitewise.app"))
    if not demo_user:
        raise HTTPException(
            status_code=401,
            detail={"code": "UNAUTHORIZED", "message": "Authentication required. Please log in."},
        )
    return demo_user


def get_current_user(
    authorization: str | None = Header(default=None),
    db: Session = Depends(get_db),
) -> User:
    return _resolve_user(authorization, db, allow_demo_fallback=False)


def get_active_user(
    authorization: str | None = Header(default=None),
    db: Session = Depends(get_db),
) -> User:
    return _resolve_user(authorization, db, allow_demo_fallback=True)
