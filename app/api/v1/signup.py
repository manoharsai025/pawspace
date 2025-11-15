"""Signup API endpoints."""

from datetime import datetime, timedelta
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import User, InviteCode, VerificationCode
from app.schemas import (
    SignupInitiateRequest,
    SignupInitiateResponse,
    VerifyCodeRequest,
    VerifyCodeResponse,
    SignupCompleteResponse,
    ResendCodeRequest,
    ResendCodeResponse,
)
from app.utils import (
    hash_invite_code,
    generate_verification_code,
    hash_verification_code,
    verify_verification_code,
    create_verification_token,
    verify_verification_token,
)
from app.services import email_service, sms_service
from app.config import settings

router = APIRouter(prefix="/signup", tags=["signup"])


@router.post(
    "/initiate",
    response_model=SignupInitiateResponse,
    status_code=status.HTTP_201_CREATED,
)
def initiate_signup(request: SignupInitiateRequest, db: Session = Depends(get_db)):
    """
    Step 1: Initiate signup with invite code.
    Creates user record and sends verification codes to email and mobile.
    """
    # Validate invite code
    hashed_invite = hash_invite_code(request.invite_code)
    invite = (
        db.query(InviteCode).filter(InviteCode.hashed_code == hashed_invite).first()
    )

    if not invite:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid invite code",
        )

    if invite.is_used:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invite code has already been used",
        )

    # Check if email already exists
    existing_email = db.query(User).filter(User.email == request.email).first()
    if existing_email:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered",
        )

    # Check if mobile already exists
    existing_mobile = (
        db.query(User).filter(User.mobile_number == request.mobile_number).first()
    )
    if existing_mobile:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Mobile number already registered",
        )

    # Create user record (unverified)
    user = User(
        email=request.email,
        mobile_number=request.mobile_number,
        email_verified=False,
        mobile_verified=False,
    )
    db.add(user)
    db.flush()  # Get user.id without committing

    # Mark invite code as used
    invite.is_used = True
    invite.used_by_user_id = user.id

    # Generate and store email verification code
    email_code = generate_verification_code()
    email_verification = VerificationCode(
        user_id=user.id,
        code_type="email",
        hashed_code=hash_verification_code(email_code),
        expires_at=datetime.utcnow()
        + timedelta(minutes=settings.verification_code_expiry_minutes),
    )
    db.add(email_verification)

    # Generate and store mobile verification code
    mobile_code = generate_verification_code()
    mobile_verification = VerificationCode(
        user_id=user.id,
        code_type="mobile",
        hashed_code=hash_verification_code(mobile_code),
        expires_at=datetime.utcnow()
        + timedelta(minutes=settings.verification_code_expiry_minutes),
    )
    db.add(mobile_verification)

    # Commit all changes
    db.commit()

    # Send verification codes
    email_sent = email_service.send_verification_code(request.email, email_code)
    sms_sent = sms_service.send_verification_code(request.mobile_number, mobile_code)

    if not email_sent:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to send email verification code",
        )

    if not sms_sent:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to send SMS verification code",
        )

    # Create verification token
    token = create_verification_token(str(user.id))

    return SignupInitiateResponse(
        user_id=str(user.id),
        verification_token=token,
        message="Verification codes sent. Please verify email and mobile.",
    )


@router.post("/verify-email", response_model=VerifyCodeResponse)
def verify_email(request: VerifyCodeRequest, db: Session = Depends(get_db)):
    """
    Step 2: Verify email with code sent to email address.
    """
    # Verify JWT token
    user_id = verify_verification_token(request.verification_token)
    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired verification token",
        )

    # Get user
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )

    # Get latest unused email verification code
    verification = (
        db.query(VerificationCode)
        .filter(
            VerificationCode.user_id == user_id,
            VerificationCode.code_type == "email",
            VerificationCode.is_used.is_(False),
        )
        .order_by(VerificationCode.created_at.desc())
        .first()
    )

    if not verification:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No verification code found. Please request a new code.",
        )

    # Check if expired
    if verification.is_expired:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Verification code has expired. Please request a new code.",
        )

    # Check attempts
    if verification.attempts >= settings.max_verification_attempts:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Maximum verification attempts exceeded. Please request a new code.",
        )

    # Increment attempts
    verification.attempts += 1

    # Verify code
    if not verify_verification_code(request.code, verification.hashed_code):
        db.commit()  # Save incremented attempts
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid verification code. {settings.max_verification_attempts - verification.attempts} attempts remaining.",
        )

    # Mark as used and verify email
    verification.is_used = True
    user.email_verified = True

    # If both verified, set verified_at
    if user.mobile_verified:
        user.verified_at = datetime.utcnow()

    db.commit()

    return VerifyCodeResponse(
        email_verified=user.email_verified,
        mobile_verified=user.mobile_verified,
        message=(
            "Email verified successfully."
            if not user.mobile_verified
            else "Signup complete! Welcome to Pet Community."
        ),
    )


@router.post("/verify-mobile", response_model=SignupCompleteResponse)
def verify_mobile(request: VerifyCodeRequest, db: Session = Depends(get_db)):
    """
    Step 3: Verify mobile with code sent to mobile number.
    """
    # Verify JWT token
    user_id = verify_verification_token(request.verification_token)
    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired verification token",
        )

    # Get user
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )

    # Get latest unused mobile verification code
    verification = (
        db.query(VerificationCode)
        .filter(
            VerificationCode.user_id == user_id,
            VerificationCode.code_type == "mobile",
            VerificationCode.is_used.is_(False),
        )
        .order_by(VerificationCode.created_at.desc())
        .first()
    )

    if not verification:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No verification code found. Please request a new code.",
        )

    # Check if expired
    if verification.is_expired:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Verification code has expired. Please request a new code.",
        )

    # Check attempts
    if verification.attempts >= settings.max_verification_attempts:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Maximum verification attempts exceeded. Please request a new code.",
        )

    # Increment attempts
    verification.attempts += 1

    # Verify code
    if not verify_verification_code(request.code, verification.hashed_code):
        db.commit()  # Save incremented attempts
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid verification code. {settings.max_verification_attempts - verification.attempts} attempts remaining.",
        )

    # Mark as used and verify mobile
    verification.is_used = True
    user.mobile_verified = True

    # If both verified, set verified_at
    if user.email_verified:
        user.verified_at = datetime.utcnow()

    db.commit()

    return SignupCompleteResponse(
        user_id=str(user.id),
        email=user.email,
        mobile_number=user.mobile_number,
        email_verified=user.email_verified,
        mobile_verified=user.mobile_verified,
        verified_at=user.verified_at,
        message="Signup complete! Welcome to Pet Community.",
    )


@router.post("/resend-code", response_model=ResendCodeResponse)
def resend_code(request: ResendCodeRequest, db: Session = Depends(get_db)):
    """
    Resend verification code (email or mobile).
    Rate limited to prevent abuse.
    """
    # Verify JWT token
    user_id = verify_verification_token(request.verification_token)
    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired verification token",
        )

    # Get user
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )

    # Check if already verified
    if request.code_type == "email" and user.email_verified:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already verified",
        )
    if request.code_type == "mobile" and user.mobile_verified:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Mobile already verified",
        )

    # Check rate limiting (max resends in last 15 minutes)
    recent_codes = (
        db.query(VerificationCode)
        .filter(
            VerificationCode.user_id == user_id,
            VerificationCode.code_type == request.code_type,
            VerificationCode.created_at >= datetime.utcnow() - timedelta(minutes=15),
        )
        .count()
    )

    if recent_codes >= settings.max_code_resends:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Too many resend requests. Please wait before requesting another code.",
        )

    # Invalidate old codes
    db.query(VerificationCode).filter(
        VerificationCode.user_id == user_id,
        VerificationCode.code_type == request.code_type,
        VerificationCode.is_used.is_(False),
    ).update({"is_used": True})

    # Generate new code
    new_code = generate_verification_code()
    verification = VerificationCode(
        user_id=user.id,
        code_type=request.code_type,
        hashed_code=hash_verification_code(new_code),
        expires_at=datetime.utcnow()
        + timedelta(minutes=settings.verification_code_expiry_minutes),
    )
    db.add(verification)
    db.commit()

    # Send code
    if request.code_type == "email":
        sent = email_service.send_verification_code(user.email, new_code)
        target = user.email
    else:
        sent = sms_service.send_verification_code(user.mobile_number, new_code)
        target = user.mobile_number

    if not sent:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to send {request.code_type} verification code",
        )

    return ResendCodeResponse(
        message=f"New verification code sent to {target}",
        code_type=request.code_type,
    )
