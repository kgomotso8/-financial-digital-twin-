"""Persistent TinyDB storage for user accounts and financial twins."""

from __future__ import annotations

import os
import uuid
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, Optional

from passlib.context import CryptContext
from tinydb import Query, TinyDB


_DB_PATH = Path(
    os.getenv(
        "KGRINXT_DB_PATH",
        str(Path(__file__).resolve().parents[2] / "data" / "db.json"),
    )
)
_DB_PATH.parent.mkdir(parents=True, exist_ok=True)
_db = TinyDB(_DB_PATH)
_user_table = _db.table("users")
_twin_table = _db.table("twins")
_pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_password(password: str) -> str:
    """Return a salted password hash."""
    if not password:
        raise ValueError("Password cannot be empty.")
    return _pwd_context.hash(password)


def verify_password(plain: str, hashed: str) -> bool:
    """Check a password against its stored hash."""
    try:
        return _pwd_context.verify(plain, hashed)
    except (ValueError, TypeError):
        return False


def get_user_by_email(email: str) -> Optional[Dict[str, Any]]:
    """Return the user record for an email address, if one exists."""
    user_query = Query()
    result = _user_table.search(user_query.email == email.strip().lower())
    return result[0] if result else None


def create_user(
    email: str, password: str, full_name: Optional[str] = None
) -> Dict[str, Any]:
    """Create a user account or raise ValueError when the email is taken."""
    normalized_email = email.strip().lower()
    if not normalized_email or "@" not in normalized_email:
        raise ValueError("A valid email address is required.")
    if get_user_by_email(normalized_email):
        raise ValueError("An account with this email address already exists.")

    record = {
        "id": str(uuid.uuid4()),
        "email": normalized_email,
        "hashed_password": hash_password(password),
        "full_name": full_name.strip() if full_name else None,
        "created_at": datetime.utcnow().isoformat() + "Z",
    }
    _user_table.insert(record)
    return record


def get_twin(twin_id: str) -> Optional[Dict[str, Any]]:
    """Return a persisted digital twin, if it exists."""
    twin_query = Query()
    result = _twin_table.search(twin_query.twin_id == twin_id)
    return result[0] if result else None


def save_twin(twin_data: Dict[str, Any]) -> None:
    """Insert or replace a digital twin state."""
    twin_id = twin_data.get("twin_id")
    if not twin_id:
        raise ValueError("twin_data must contain 'twin_id'.")
    twin_query = Query()
    _twin_table.upsert(twin_data, twin_query.twin_id == twin_id)


def delete_twin(twin_id: str) -> None:
    """Delete a persisted digital twin."""
    twin_query = Query()
    _twin_table.remove(twin_query.twin_id == twin_id)
