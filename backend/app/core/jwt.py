"""
JWT Token Management Module.
"""

from datetime import datetime, timedelta
from typing import Optional, Dict, Any
from jose import JWTError, jwt
import logging

# Import settings để lấy SECRET_KEY, ALGORITHM, và expire times
from app.config import settings

logger = logging.getLogger(__name__)


def create_access_token(
    data: Dict[str, Any],
    expires_delta: Optional[timedelta] = None
) -> str:
    """
    Tạo JWT access token.
    
    Args:
        data: Dictionary chứa thông tin user (username, user_id, etc.)
        expires_delta: Thời gian hết hạn (optional). Nếu None, dùng default từ settings.
        
    Returns:
        str: JWT token string
        
    Example:
        >>> token = create_access_token({"sub": "john", "user_id": 1})
        >>> print(token)
        eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
    """
    # Copy data để không modify original dict
    to_encode = data.copy()
    
    # Tính thời gian hết hạn
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(
            minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES
        )
    
    # Thêm thông tin vào payload
    to_encode.update({
        "exp": expire,  # Expiration time
        "iat": datetime.utcnow(),  # Issued at time
        "type": "access"  # Token type để phân biệt với refresh token
    })
    
    # Encode JWT
    encoded_jwt = jwt.encode(
        to_encode,
        settings.SECRET_KEY,
        algorithm=settings.ALGORITHM
    )
    
    logger.debug(f"Created access token for user: {data.get('sub', 'unknown')}")
    
    return encoded_jwt


def decode_token(token: str) -> Optional[Dict[str, Any]]:
    """
    Decode và verify JWT token.
    
    Args:
        token: JWT token string
        
    Returns:
        Dict với payload nếu token hợp lệ, None nếu token invalid
        
    Example:
        >>> token = create_access_token({"sub": "john"})
        >>> payload = decode_token(token)
        >>> print(payload["sub"])
        john
    """
    try:
        # Decode và verify token
        payload = jwt.decode(
            token,
            settings.SECRET_KEY,
            algorithms=[settings.ALGORITHM]
        )
        
        logger.debug(f"Successfully decoded token for user: {payload.get('sub', 'unknown')}")
        return payload
        
    except JWTError as e:
        # Token invalid, expired, hoặc signature không đúng
        logger.warning(f"Failed to decode token: {str(e)}")
        return None
    
    except Exception as e:
        # Các lỗi khác
        logger.error(f"Unexpected error decoding token: {str(e)}")
        return None

def get_token_data(token: str, token_type: str = "access") -> Optional[Dict[str, Any]]:
    """
    Helper function để lấy data từ token một cách an toàn.
    Tương tự verify_token nhưng có tên rõ ràng hơn.
    
    Args:
        token: JWT token string
        token_type: Loại token ("access" hoặc "refresh")
        
    Returns:
        Dict với user data nếu token hợp lệ, None nếu không
        
    Example:
        >>> token = create_access_token({"sub": "john", "user_id": 1})
        >>> data = get_token_data(token)
        >>> username = data["sub"]
        >>> user_id = data["user_id"]
    """
    return verify_token(token, token_type)


def extract_user_from_token(token: str) -> Optional[Dict[str, str]]:
    """
    Extract thông tin user cơ bản từ token.
    
    Args:
        token: JWT token string
        
    Returns:
        Dict với username và user_id, hoặc None nếu token invalid
        
    Example:
        >>> token = create_access_token({"sub": "john", "user_id": 1})
        >>> user = extract_user_from_token(token)
        >>> print(user)
        {"username": "john", "user_id": 1}
    """
    payload = verify_token(token, "access")
    
    if not payload:
        return None
    
    return {
        "username": payload.get("sub"),
        "user_id": payload.get("user_id")
    }


def is_token_expired(token: str) -> bool:
    """
    Kiểm tra xem token đã hết hạn chưa.
    
    Args:
        token: JWT token string
        
    Returns:
        True nếu token hết hạn hoặc invalid, False nếu còn hợp lệ
        
    Example:
        >>> token = create_access_token({"sub": "john"})
        >>> is_token_expired(token)
        False
    """
    payload = decode_token(token)
    
    if not payload:
        # Token invalid hoặc có lỗi
        return True
    
    # Lấy expiration time
    exp = payload.get("exp")
    if not exp:
        return True
    
    # So sánh với thời gian hiện tại
    current_time = datetime.utcnow().timestamp()
    
    return current_time > exp


def get_token_remaining_time(token: str) -> Optional[int]:
    """
    Lấy thời gian còn lại của token (tính bằng giây).
    
    Args:
        token: JWT token string
        
    Returns:
        Số giây còn lại, hoặc None nếu token invalid/expired
        
    Example:
        >>> token = create_access_token({"sub": "john"})
        >>> remaining = get_token_remaining_time(token)
        >>> print(f"Token expires in {remaining} seconds")
    """
    try:
        payload = decode_token(token)
        
        if not payload:
            return None
        
        exp = payload.get("exp")
        if not exp:
            return None
        
        current_time = datetime.utcnow().timestamp()
        remaining = int(exp - current_time)
        
        # Nếu đã hết hạn, trả về 0
        return max(0, remaining)
        
    except JWTError as e:
        # Token invalid, expired, hoặc signature không đúng
        logger.warning(f"Failed to decode token: {str(e)}")
        return None
    
    except Exception as e:
        # Các lỗi khác
        logger.error(f"Unexpected error decoding token: {str(e)}")
        return None


def verify_token(token: str, token_type: str = "access") -> Optional[Dict[str, Any]]:
    """
    Verify token và kiểm tra type (access hoặc refresh).
    
    Args:
        token: JWT token string
        token_type: Loại token cần verify ("access" hoặc "refresh")
        
    Returns:
        Dict với payload nếu token hợp lệ và đúng type, None nếu không
        
    Example:
        >>> access_token = create_access_token({"sub": "john"})
        >>> payload = verify_token(access_token, "access")  # ✅ OK
        >>> payload = verify_token(access_token, "refresh")  # ❌ None (wrong type)
    """
    try:
        # Decode token trước
        payload = decode_token(token)
        
        if payload is None:
            logger.warning("Token verification failed: invalid token")
            return None
        
        # Kiểm tra token type
        if payload.get("type") != token_type:
            logger.warning(
                f"Token type mismatch: expected '{token_type}', got '{payload.get('type')}'"
            )
            return None
        
        logger.debug(f"Token verified successfully: type={token_type}, user={payload.get('sub')}")
        return payload
        
    except Exception as e:
        # Các lỗi khác
        logger.error(f"Unexpected error decoding token: {str(e)}")
        return None


def create_refresh_token(data: Dict[str, Any]) -> str:
    """
    Tạo JWT refresh token với thời gian sống lâu hơn.
    
    Args:
        data: Dictionary chứa thông tin user
        
    Returns:
        str: JWT refresh token string
        
    Example:
        >>> refresh = create_refresh_token({"sub": "john", "user_id": 1})
        >>> print(refresh)
        eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
    """
    to_encode = data.copy()
    
    # Refresh token có thời gian hết hạn lâu hơn (mặc định 7 ngày)
    expire = datetime.utcnow() + timedelta(
        days=settings.REFRESH_TOKEN_EXPIRE_DAYS
    )
    
    to_encode.update({
        "exp": expire,
        "iat": datetime.utcnow(),
        "type": "refresh"  # Đánh dấu đây là refresh token
    })
    
    encoded_jwt = jwt.encode(
        to_encode,
        settings.SECRET_KEY,
        algorithm=settings.ALGORITHM
    )
    
    logger.debug(f"Created refresh token for user: {data.get('sub', 'unknown')}")
    
    return encoded_jwt