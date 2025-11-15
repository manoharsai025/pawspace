"""Pydantic schemas for signup endpoints."""

from datetime import datetime
from typing import Optional
from pydantic import BaseModel, EmailStr, field_validator
from app.utils.validators import validate_mobile_number


class SignupInitiateRequest(BaseModel):
    """Request schema for initiating signup."""

    email: EmailStr
    mobile_number: str
    invite_code: str

    @field_validator("mobile_number")
    @classmethod
    def validate_mobile(cls, v: str) -> str:
        """Validate and normalize mobile number."""
        is_valid, normalized = validate_mobile_number(v)
        if not is_valid:
            raise ValueError(
                "Invalid mobile number. Please use international format (e.g., +1234567890)"
            )
        return normalized


class SignupInitiateResponse(BaseModel):
    """Response schema for signup initiation."""

    user_id: str
    verification_token: str
    message: str


class VerifyCodeRequest(BaseModel):
    """Request schema for verifying email or mobile code."""

    verification_token: str
    code: str

    @field_validator("code")
    @classmethod
    def validate_code_format(cls, v: str) -> str:
        """Validate code is 6 digits."""
        if not v.isdigit() or len(v) != 6:
            raise ValueError("Code must be exactly 6 digits")
        return v


class VerifyCodeResponse(BaseModel):
    """Response schema for code verification."""

    email_verified: bool
    mobile_verified: bool
    message: str


class SignupCompleteResponse(BaseModel):
    """Response schema for completed signup."""

    user_id: str
    email: str
    mobile_number: str
    email_verified: bool
    mobile_verified: bool
    verified_at: Optional[datetime]
    message: str


class ResendCodeRequest(BaseModel):
    """Request schema for resending verification code."""

    verification_token: str
    code_type: str

    @field_validator("code_type")
    @classmethod
    def validate_code_type(cls, v: str) -> str:
        """Validate code type is either 'email' or 'mobile'."""
        if v not in ["email", "mobile"]:
            raise ValueError("code_type must be 'email' or 'mobile'")
        return v


class ResendCodeResponse(BaseModel):
    """Response schema for code resend."""

    message: str
    code_type: str
