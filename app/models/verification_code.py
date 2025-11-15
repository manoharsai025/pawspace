"""Verification code model."""

import uuid
from datetime import datetime
from sqlalchemy import Column, String, Boolean, DateTime, Integer, ForeignKey
from sqlalchemy.orm import relationship
from app.database import Base
from app.models.user import GUID


class VerificationCode(Base):
    """Verification code model for email and mobile verification."""

    __tablename__ = "verification_codes"

    id = Column(GUID(), primary_key=True, default=uuid.uuid4)
    user_id = Column(GUID(), ForeignKey("users.id"), nullable=False, index=True)
    code_type = Column(String(10), nullable=False)  # 'email' or 'mobile'
    hashed_code = Column(String(60), nullable=False)  # bcrypt hash
    is_used = Column(Boolean, default=False, nullable=False)
    expires_at = Column(DateTime, nullable=False, index=True)
    attempts = Column(Integer, default=0, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    # Relationships
    user = relationship("User", back_populates="verification_codes")

    def __repr__(self):
        return f"<VerificationCode(id={self.id}, type={self.code_type}, user_id={self.user_id})>"

    @property
    def is_expired(self) -> bool:
        """Check if the verification code has expired."""
        return datetime.utcnow() > self.expires_at

    @property
    def is_valid(self) -> bool:
        """Check if the code is still valid (not used, not expired, attempts remaining)."""
        from app.config import settings

        return (
            not self.is_used
            and not self.is_expired
            and self.attempts < settings.max_verification_attempts
        )
