from datetime import UTC, datetime, timedelta
from typing import Any
import jwt
from pwdlib import PasswordHash
from app.core.config import get_settings

pw_hash = PasswordHash.recommended()


def hash_password(pw: str) -> str:
    return pw_hash.hash(pw)


def verify_password(plain: str, hashed: str) -> bool:
    return pw_hash.verify(plain, hashed)


def create_token(subject: str, role: str) -> str:
    s = get_settings()
    payload: dict[str, Any] = {
        "sub": subject,
        "role": role,
        "exp": datetime.now(UTC) + timedelta(minutes=s.access_token_expire_minutes),
    }
    return jwt.encode(payload, s.secret_key, algorithm=s.algorithm)


def decode_token(token: str) -> dict[str, Any]:
    s = get_settings()
    return jwt.decode(token, s.secret_key, algorithms=[s.algorithm])
