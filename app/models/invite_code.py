"""Invite code model."""

import uuid
from datetime import datetime
from sqlalchemy import Column, String, Boolean, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from app.database import Base
from app.models.user import GUID


class InviteCode(Base):
    """Invite code model for managing invite-only signups."""

    __tablename__ = "invite_codes"

    id = Column(GUID(), primary_key=True, default=uuid.uuid4)
    hashed_code = Column(String(64), unique=True, nullable=False, index=True)
    is_used = Column(Boolean, default=False, nullable=False)
    used_by_user_id = Column(GUID(), ForeignKey("users.id"), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    # Relationships
    user = relationship(
        "User", back_populates="invite_code", foreign_keys=[used_by_user_id]
    )

    def __repr__(self):
        return f"<InviteCode(id={self.id}, is_used={self.is_used})>"
