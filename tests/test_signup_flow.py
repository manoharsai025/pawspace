"""Integration tests for signup flow."""

import pytest
from app.models import User, InviteCode, VerificationCode
from app.utils import hash_verification_code


class TestSignupInitiate:
    """Tests for signup initiation endpoint."""

    def test_successful_signup_initiation(self, client, valid_invite_code):
        """Test successful signup with valid invite code."""
        response = client.post(
            "/api/v1/signup/initiate",
            json={
                "email": "test@example.com",
                "mobile_number": "+12025551234",
                "invite_code": valid_invite_code,
            },
        )

        assert response.status_code == 201
        data = response.json()
        assert "user_id" in data
        assert "verification_token" in data
        assert "message" in data

    def test_signup_with_invalid_invite_code(self, client):
        """Test signup rejection with invalid invite code."""
        response = client.post(
            "/api/v1/signup/initiate",
            json={
                "email": "test@example.com",
                "mobile_number": "+12025551234",
                "invite_code": "invalid-code",
            },
        )

        assert response.status_code == 400
        assert "Invalid invite code" in response.json()["detail"]

    def test_signup_with_used_invite_code(self, client, used_invite_code):
        """Test signup rejection with already-used invite code."""
        response = client.post(
            "/api/v1/signup/initiate",
            json={
                "email": "test@example.com",
                "mobile_number": "+12025551234",
                "invite_code": used_invite_code,
            },
        )

        assert response.status_code == 400
        assert "already been used" in response.json()["detail"]

    def test_signup_with_duplicate_email(self, client, valid_invite_code, db):
        """Test signup rejection with duplicate email."""
        # Create existing user
        existing_user = User(
            email="test@example.com",
            mobile_number="+9876543210",
            email_verified=True,
            mobile_verified=True,
        )
        db.add(existing_user)
        db.commit()

        response = client.post(
            "/api/v1/signup/initiate",
            json={
                "email": "test@example.com",
                "mobile_number": "+12025551234",
                "invite_code": valid_invite_code,
            },
        )

        assert response.status_code == 400
        assert "Email already registered" in response.json()["detail"]

    def test_signup_with_duplicate_mobile(self, client, valid_invite_code, db):
        """Test signup rejection with duplicate mobile number."""
        # Create existing user
        existing_user = User(
            email="other@example.com",
            mobile_number="+12025551234",
            email_verified=True,
            mobile_verified=True,
        )
        db.add(existing_user)
        db.commit()

        response = client.post(
            "/api/v1/signup/initiate",
            json={
                "email": "test@example.com",
                "mobile_number": "+12025551234",
                "invite_code": valid_invite_code,
            },
        )

        assert response.status_code == 400
        assert "Mobile number already registered" in response.json()["detail"]

    def test_signup_with_invalid_email_format(self, client, valid_invite_code):
        """Test signup rejection with invalid email format."""
        response = client.post(
            "/api/v1/signup/initiate",
            json={
                "email": "not-an-email",
                "mobile_number": "+12025551234",
                "invite_code": valid_invite_code,
            },
        )

        assert response.status_code == 422  # Pydantic validation error

    def test_signup_with_invalid_mobile_format(self, client, valid_invite_code):
        """Test signup rejection with invalid mobile format."""
        response = client.post(
            "/api/v1/signup/initiate",
            json={
                "email": "test@example.com",
                "mobile_number": "123",  # Too short
                "invite_code": valid_invite_code,
            },
        )

        assert response.status_code == 422  # Pydantic validation error

    def test_invite_code_marked_as_used(self, client, valid_invite_code, db):
        """Test that invite code is marked as used after signup."""
        response = client.post(
            "/api/v1/signup/initiate",
            json={
                "email": "test@example.com",
                "mobile_number": "+12025551234",
                "invite_code": valid_invite_code,
            },
        )

        assert response.status_code == 201

        # Check invite code is marked as used
        from app.utils import hash_invite_code

        hashed = hash_invite_code(valid_invite_code)
        invite = db.query(InviteCode).filter(InviteCode.hashed_code == hashed).first()
        assert invite.is_used is True
        assert invite.used_by_user_id is not None


class TestEmailVerification:
    """Tests for email verification endpoint."""

    def test_successful_email_verification(self, client, valid_invite_code, db):
        """Test successful email verification."""
        # Initiate signup
        response = client.post(
            "/api/v1/signup/initiate",
            json={
                "email": "test@example.com",
                "mobile_number": "+12025551234",
                "invite_code": valid_invite_code,
            },
        )
        assert response.status_code == 201
        token = response.json()["verification_token"]
        user_id = response.json()["user_id"]

        # Get the verification code from database
        verification = (
            db.query(VerificationCode)
            .filter(
                VerificationCode.user_id == user_id,
                VerificationCode.code_type == "email",
            )
            .first()
        )

        # For testing, we need to know the plaintext code
        # In real scenario, it's sent via email
        # Here we'll create a known code
        test_code = "123456"
        verification.hashed_code = hash_verification_code(test_code)
        db.commit()

        # Verify email
        response = client.post(
            "/api/v1/signup/verify-email",
            json={"verification_token": token, "code": test_code},
        )

        assert response.status_code == 200
        data = response.json()
        assert data["email_verified"] is True

    def test_email_verification_with_invalid_token(self, client):
        """Test email verification with invalid JWT token."""
        response = client.post(
            "/api/v1/signup/verify-email",
            json={"verification_token": "invalid-token", "code": "123456"},
        )

        assert response.status_code == 401

    def test_email_verification_with_wrong_code(self, client, valid_invite_code, db):
        """Test email verification with incorrect code."""
        # Initiate signup
        response = client.post(
            "/api/v1/signup/initiate",
            json={
                "email": "test@example.com",
                "mobile_number": "+12025551234",
                "invite_code": valid_invite_code,
            },
        )
        token = response.json()["verification_token"]
        user_id = response.json()["user_id"]

        # Set known code
        verification = (
            db.query(VerificationCode)
            .filter(
                VerificationCode.user_id == user_id,
                VerificationCode.code_type == "email",
            )
            .first()
        )
        verification.hashed_code = hash_verification_code("123456")
        db.commit()

        # Try with wrong code
        response = client.post(
            "/api/v1/signup/verify-email",
            json={"verification_token": token, "code": "654321"},
        )

        assert response.status_code == 400
        assert "Invalid verification code" in response.json()["detail"]

    def test_email_verification_attempts_limit(self, client, valid_invite_code, db):
        """Test that verification is blocked after max attempts."""
        # Initiate signup
        response = client.post(
            "/api/v1/signup/initiate",
            json={
                "email": "test@example.com",
                "mobile_number": "+12025551234",
                "invite_code": valid_invite_code,
            },
        )
        token = response.json()["verification_token"]
        user_id = response.json()["user_id"]

        # Set known code
        verification = (
            db.query(VerificationCode)
            .filter(
                VerificationCode.user_id == user_id,
                VerificationCode.code_type == "email",
            )
            .first()
        )
        verification.hashed_code = hash_verification_code("123456")
        db.commit()

        # Try wrong code 3 times
        for _ in range(3):
            response = client.post(
                "/api/v1/signup/verify-email",
                json={"verification_token": token, "code": "000000"},
            )
            assert response.status_code == 400

        # 4th attempt should be blocked
        response = client.post(
            "/api/v1/signup/verify-email",
            json={"verification_token": token, "code": "123456"},
        )
        assert response.status_code == 400
        assert "Maximum verification attempts exceeded" in response.json()["detail"]


class TestMobileVerification:
    """Tests for mobile verification endpoint."""

    def test_successful_mobile_verification(self, client, valid_invite_code, db):
        """Test successful mobile verification."""
        # Initiate signup
        response = client.post(
            "/api/v1/signup/initiate",
            json={
                "email": "test@example.com",
                "mobile_number": "+12025551234",
                "invite_code": valid_invite_code,
            },
        )
        token = response.json()["verification_token"]
        user_id = response.json()["user_id"]

        # Set known code
        verification = (
            db.query(VerificationCode)
            .filter(
                VerificationCode.user_id == user_id,
                VerificationCode.code_type == "mobile",
            )
            .first()
        )
        test_code = "654321"
        verification.hashed_code = hash_verification_code(test_code)
        db.commit()

        # Verify mobile
        response = client.post(
            "/api/v1/signup/verify-mobile",
            json={"verification_token": token, "code": test_code},
        )

        assert response.status_code == 200
        data = response.json()
        assert data["mobile_verified"] is True


class TestCodeResend:
    """Tests for code resend endpoint."""

    def test_successful_code_resend(self, client, valid_invite_code, db):
        """Test successful code resend."""
        # Initiate signup
        response = client.post(
            "/api/v1/signup/initiate",
            json={
                "email": "test@example.com",
                "mobile_number": "+12025551234",
                "invite_code": valid_invite_code,
            },
        )
        token = response.json()["verification_token"]

        # Resend email code
        response = client.post(
            "/api/v1/signup/resend-code",
            json={"verification_token": token, "code_type": "email"},
        )

        assert response.status_code == 200
        data = response.json()
        assert data["code_type"] == "email"

    def test_resend_code_rate_limiting(self, client, valid_invite_code, db):
        """Test that code resend is rate limited."""
        # Initiate signup
        response = client.post(
            "/api/v1/signup/initiate",
            json={
                "email": "test@example.com",
                "mobile_number": "+12025551234",
                "invite_code": valid_invite_code,
            },
        )
        token = response.json()["verification_token"]

        # Try to resend 3 times (max allowed)
        for _ in range(2):  # Already have 1 from initiate
            response = client.post(
                "/api/v1/signup/resend-code",
                json={"verification_token": token, "code_type": "email"},
            )
            assert response.status_code == 200

        # 4th attempt should be rate limited
        response = client.post(
            "/api/v1/signup/resend-code",
            json={"verification_token": token, "code_type": "email"},
        )
        assert response.status_code == 429
