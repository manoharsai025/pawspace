"""JWT token handling for verification sessions."""

from datetime import datetime, timedelta
from typing import Optional
from jose import JWTError, jwt
from app.config import settings


def create_verification_token(user_id: str) -> str:
    """
    Create a JWT token for verification session.

    Args:
        user_id: UUID of the user

    Returns:
        JWT token string
    """
    expire = datetime.utcnow() + timedelta(minutes=settings.jwt_expiry_minutes)

    payload = {
        "user_id": str(user_id),
        "purpose": "signup_verification",
        "exp": expire,
        "iat": datetime.utcnow(),
    }

    token = jwt.encode(payload, settings.jwt_secret, algorithm=settings.jwt_algorithm)
    return token


def verify_verification_token(token: str) -> Optional[str]:
    """
    Verify and decode a verification JWT token.

    Args:
        token: JWT token string

    Returns:
        User ID if valid, None otherwise
    """
    try:
        payload = jwt.decode(
            token, settings.jwt_secret, algorithms=[settings.jwt_algorithm]
        )

        # Verify purpose
        if payload.get("purpose") != "signup_verification":
            return None

        user_id = payload.get("user_id")
        return user_id

    except JWTError:
        return None
