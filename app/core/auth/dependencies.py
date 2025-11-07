"""
Authentication dependencies for FastAPI
"""

from typing import Optional, List
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

from app.core.exceptions import AuthenticationError, AuthorizationError
from .jwt_handler import verify_token

# Security scheme
security = HTTPBearer()


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    """
    Dependency to get current authenticated user

    Args:
        credentials: Bearer token credentials

    Returns:
        User object

    Raises:
        HTTPException: If authentication fails
    """
    try:
        token = credentials.credentials
        token_data = verify_token(token)

        # Import here to avoid circular dependency
        from app.database.database import get_db
        from app.database.models import User
        from sqlalchemy import select

        # Get user from database
        async for db in get_db():
            result = await db.execute(
                select(User).where(User.username == token_data.username)
            )
            user = result.scalar_one_or_none()

            if user is None:
                raise AuthenticationError("User not found")

            if not user.is_active:
                raise AuthenticationError("User account is inactive")

            return user

    except AuthenticationError as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(e),
            headers={"WWW-Authenticate": "Bearer"},
        )


async def get_current_active_user(
    current_user = Depends(get_current_user)
):
    """
    Dependency to get current active user

    Args:
        current_user: Current user from get_current_user

    Returns:
        User object

    Raises:
        HTTPException: If user is inactive
    """
    if not current_user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User account is inactive"
        )
    return current_user


async def get_current_premium_user(
    current_user = Depends(get_current_active_user)
):
    """
    Dependency to get current premium user

    Args:
        current_user: Current user

    Returns:
        User object

    Raises:
        HTTPException: If user is not premium
    """
    if not current_user.is_premium:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Premium subscription required"
        )
    return current_user


def require_role(required_roles: List[str]):
    """
    Dependency factory to require specific roles

    Args:
        required_roles: List of required roles

    Returns:
        Dependency function
    """

    async def role_checker(current_user = Depends(get_current_active_user)):
        user_roles = getattr(current_user, "roles", [])

        if not any(role in user_roles for role in required_roles):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Required roles: {', '.join(required_roles)}"
            )

        return current_user

    return role_checker


# Optional authentication (doesn't require token)
async def get_optional_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(HTTPBearer(auto_error=False))
):
    """
    Optional authentication dependency

    Args:
        credentials: Optional bearer token

    Returns:
        User object or None
    """
    if credentials is None:
        return None

    try:
        return await get_current_user(credentials)
    except HTTPException:
        return None
