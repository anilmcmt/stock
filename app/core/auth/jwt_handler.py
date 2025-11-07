"""
JWT token handling
"""

from datetime import datetime, timedelta
from typing import Optional, Dict, Any
import jwt
from jwt import PyJWTError

from app.core.simple_config import settings
from app.core.exceptions import AuthenticationError
from app.schemas.user import TokenData


def create_access_token(
    data: Dict[str, Any],
    expires_delta: Optional[timedelta] = None
) -> str:
    """
    Create a JWT access token

    Args:
        data: Data to encode in the token
        expires_delta: Optional expiration time delta

    Returns:
        Encoded JWT token
    """
    to_encode = data.copy()

    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=settings.JWT_EXPIRE_MINUTES)

    to_encode.update({
        "exp": expire,
        "iat": datetime.utcnow(),
        "type": "access"
    })

    encoded_jwt = jwt.encode(
        to_encode,
        settings.SECRET_KEY,
        algorithm=settings.JWT_ALGORITHM
    )

    return encoded_jwt


def verify_token(token: str) -> TokenData:
    """
    Verify and decode a JWT token

    Args:
        token: JWT token to verify

    Returns:
        TokenData with decoded information

    Raises:
        AuthenticationError: If token is invalid
    """
    try:
        payload = jwt.decode(
            token,
            settings.SECRET_KEY,
            algorithms=[settings.JWT_ALGORITHM]
        )

        username: Optional[str] = payload.get("sub")
        user_id: Optional[int] = payload.get("user_id")
        scopes: list = payload.get("scopes", [])

        if username is None:
            raise AuthenticationError("Invalid token: missing username")

        return TokenData(
            username=username,
            user_id=user_id,
            scopes=scopes
        )

    except PyJWTError as e:
        raise AuthenticationError(f"Invalid token: {str(e)}")


async def get_current_user(token: str):
    """
    Get current user from JWT token

    Args:
        token: JWT access token

    Returns:
        User object

    Raises:
        AuthenticationError: If token is invalid or user not found
    """
    token_data = verify_token(token)

    # Import here to avoid circular dependency
    from app.database.database import get_db
    from app.database.models import User

    # Get user from database
    db = await anext(get_db())
    user = await db.query(User).filter(User.username == token_data.username).first()

    if user is None:
        raise AuthenticationError("User not found")

    if not user.is_active:
        raise AuthenticationError("User account is inactive")

    return user


def create_refresh_token(data: Dict[str, Any]) -> str:
    """
    Create a JWT refresh token

    Args:
        data: Data to encode in the token

    Returns:
        Encoded JWT refresh token
    """
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(days=30)  # Refresh tokens last 30 days

    to_encode.update({
        "exp": expire,
        "iat": datetime.utcnow(),
        "type": "refresh"
    })

    encoded_jwt = jwt.encode(
        to_encode,
        settings.SECRET_KEY,
        algorithm=settings.JWT_ALGORITHM
    )

    return encoded_jwt
