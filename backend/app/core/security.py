from passlib.context import CryptContext
# Import JWT functions từ jwt module
from app.core.jwt import (
    create_access_token,
    create_refresh_token,
    decode_token,
    verify_token,
    get_token_data,
    extract_user_from_token,
    is_token_expired,
    get_token_remaining_time
)


# Password hashing context
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a password against a hash"""
    return pwd_context.verify(plain_password, hashed_password)


def get_password_hash(password: str) -> str:
    """Hash a password"""
    return pwd_context.hash(password)


# Re-export JWT functions để có thể import trực tiếp từ security
__all__ = [
    'verify_password',
    'get_password_hash',
    'create_access_token',
    'create_refresh_token',
    'decode_token',
    'verify_token',
    'get_token_data',
    'extract_user_from_token',
    'is_token_expired',
    'get_token_remaining_time'
]