"""Pytest configuration and fixtures."""

import os
import pytest
from unittest.mock import Mock, patch
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from fastapi.testclient import TestClient

# Set test environment variables before importing app
os.environ["DATABASE_URL"] = "sqlite:///./test.db"
os.environ["HMAC_PEPPER"] = "test-pepper-secret-minimum-32-characters-long"
os.environ["JWT_SECRET"] = "test-jwt-secret-minimum-32-characters-long"
os.environ["SMTP_HOST"] = "smtp.gmail.com"
os.environ["SMTP_PORT"] = "587"
os.environ["SMTP_USERNAME"] = "test@example.com"
os.environ["SMTP_PASSWORD"] = "test-password"
os.environ["SMS_PROVIDER"] = "simulated"

from app.database import Base, get_db
from app.main import app
from app.models import InviteCode
from app.utils import hash_invite_code, generate_invite_code
from app.services import email_service, sms_service


# Test database setup
SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"
engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture(scope="function")
def db():
    """Create a fresh database for each test."""
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)


@pytest.fixture(scope="function")
def client(db):
    """Create a test client with database dependency override and mocked services."""

    def override_get_db():
        try:
            yield db
        finally:
            pass

    # Mock email and SMS services to always return True
    with (
        patch.object(email_service, "send_verification_code", return_value=True),
        patch.object(sms_service, "send_verification_code", return_value=True),
    ):

        app.dependency_overrides[get_db] = override_get_db
        with TestClient(app) as test_client:
            yield test_client
        app.dependency_overrides.clear()


@pytest.fixture
def valid_invite_code(db):
    """Create a valid invite code in the database."""
    original_code = generate_invite_code()
    hashed_code = hash_invite_code(original_code)

    invite = InviteCode(hashed_code=hashed_code, is_used=False)
    db.add(invite)
    db.commit()

    return original_code


@pytest.fixture
def used_invite_code(db):
    """Create a used invite code in the database."""
    original_code = generate_invite_code()
    hashed_code = hash_invite_code(original_code)

    invite = InviteCode(hashed_code=hashed_code, is_used=True)
    db.add(invite)
    db.commit()

    return original_code
