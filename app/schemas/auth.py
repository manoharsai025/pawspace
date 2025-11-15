"""Pydantic schemas for authentication endpoints."""
from pydantic import BaseModel, EmailStr


class LoginRequest(BaseModel):
    """Request schema for login."""
    email: EmailStr
    password: str


class LoginResponse(BaseModel):
    """Response schema for login."""
    access_token: str
    token_type: str = "bearer"
    user_id: str
    email: str
    message: str


class SetPasswordRequest(BaseModel):
    """Request schema for setting password after signup."""
    verification_token: str
    password: str
    confirm_password: str


class SetPasswordResponse(BaseModel):
    """Response schema for setting password."""
    message: str
    can_login: bool
