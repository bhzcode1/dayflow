"""Password hashing and signed access tokens."""
import logging
import os
import secrets
from datetime import datetime, timedelta, timezone

import jwt
from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerificationError

logger = logging.getLogger(__name__)

ALGORITHM = "HS256"
TOKEN_MINUTES = int(os.getenv("ACCESS_TOKEN_MINUTES", "60"))

_secret = os.getenv("JWT_SECRET", "")
if _secret and len(_secret) < 32:
    raise RuntimeError("JWT_SECRET must be at least 32 characters long")
if not _secret:
    # Safe, but everyone is signed out on restart and it only works with one worker.
    logger.warning("JWT_SECRET is not set. Using a temporary secret for this process.")
    _secret = secrets.token_urlsafe(48)

_hasher = PasswordHasher()
# Checked when an email is unknown, so response time does not reveal who has an account.
_DUMMY_HASH = _hasher.hash(secrets.token_urlsafe(16))


def hash_password(password: str) -> str:
    return _hasher.hash(password)


def is_hashed(value: str | None) -> bool:
    return bool(value) and value.startswith("$argon2")


def verify_password(password: str, stored_hash: str | None) -> bool:
    try:
        matches = _hasher.verify(stored_hash or _DUMMY_HASH, password)
    except (VerificationError, InvalidHashError):
        return False
    return matches and stored_hash is not None


def create_access_token(user_id: int) -> str:
    now = datetime.now(timezone.utc)
    payload = {"sub": str(user_id), "iat": now, "exp": now + timedelta(minutes=TOKEN_MINUTES)}
    return jwt.encode(payload, _secret, algorithm=ALGORITHM)


def read_access_token(token: str) -> int | None:
    """Return the user id, or None if the token is invalid or expired."""
    try:
        payload = jwt.decode(token, _secret, algorithms=[ALGORITHM], options={"require": ["sub", "exp"]})
        return int(payload["sub"])
    except (jwt.PyJWTError, ValueError):
        return None
