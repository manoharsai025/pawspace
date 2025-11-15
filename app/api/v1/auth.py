"""Authentication API endpoints."""
from datetime import datetime, timedelta
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import User
from app.schemas.auth import LoginRequest, LoginResponse, SetPasswordRequest, SetPasswordResponse
from app.utils.security import pwd_context
from app.utils.jwt_handler import create_verification_token, verify_verification_token
from app.config import settings

router = APIRouter(prefix="/auth", tags=["authentication"])


def create_access_token(user_id: str, email: str) -> str:
    """Create JWT access token for authenticated user."""
    from jose import jwt
    
    expire = datetime.utcnow() + timedelta(days=30)  # 30 days expiry
    
    payload = {
        "user_id": str(user_id),
        "email": email,
        "purpose": "access",
        "exp": expire,
        "iat": datetime.utcnow(),
    }
    
    token = jwt.encode(payload, settings.jwt_secret, algorithm=settings.jwt_algorithm)
    return token


@router.post("/set-password", response_model=SetPasswordResponse)
def set_password(request: SetPasswordRequest, db: Session = Depends(get_db)):
    """
    Set password after signup (during verification flow).
    This allows users to set their password before completing verification.
    """
    # Verify JWT token
    user_id = verify_verification_token(request.verification_token)
    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired verification token",
        )
    
    # Validate passwords match
    if request.password != request.confirm_password:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Passwords do not match",
        )
    
    # Validate password strength
    if len(request.password) < 8:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Password must be at least 8 characters long",
        )
    
    # Get user
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )
    
    # Hash and store password
    user.password_hash = pwd_context.hash(request.password)
    db.commit()
    
    return SetPasswordResponse(
        message="Password set successfully. You can now login after verification.",
        can_login=user.email_verified and user.mobile_verified
    )


@router.post("/login", response_model=LoginResponse)
def login(request: LoginRequest, db: Session = Depends(get_db)):
    """
    Login with email and password.
    Returns JWT access token for authenticated sessions.
    """
    # Find user by email
    user = db.query(User).filter(User.email == request.email).first()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
        )
    
    # Check if user has set password
    if not user.password_hash:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Please complete signup process first",
        )
    
    # Verify password
    if not pwd_context.verify(request.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
        )
    
    # Check if user is verified
    if not user.email_verified or not user.mobile_verified:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Please complete email and mobile verification first",
        )
    
    # Update last login
    user.last_login = datetime.utcnow()
    db.commit()
    
    # Create access token
    access_token = create_access_token(str(user.id), user.email)
    
    return LoginResponse(
        access_token=access_token,
        user_id=str(user.id),
        email=user.email,
        message="Login successful"
    )
