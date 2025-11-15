"""Unit tests for validators."""

import pytest
from app.utils.validators import (
    validate_email,
    validate_mobile_number,
    is_disposable_email,
)


class TestEmailValidation:
    """Tests for email validation."""

    def test_valid_email_formats(self):
        """Test that valid email formats are accepted."""
        valid_emails = [
            "user@example.com",
            "test.user@example.com",
            "user+tag@example.co.uk",
            "user_name@example-domain.com",
            "123@example.com",
        ]

        for email in valid_emails:
            assert validate_email(email) is True, f"Failed for: {email}"

    def test_invalid_email_formats(self):
        """Test that invalid email formats are rejected."""
        invalid_emails = [
            "not-an-email",
            "@example.com",
            "user@",
            "user @example.com",
            "user@.com",
            "user@example",
            "",
        ]

        for email in invalid_emails:
            assert validate_email(email) is False, f"Should fail for: {email}"


class TestMobileValidation:
    """Tests for mobile number validation."""

    def test_valid_mobile_numbers(self):
        """Test that valid mobile numbers are accepted and normalized."""
        valid_numbers = [
            ("+12025551234", "+12025551234"),  # US number
            ("+447911123456", "+447911123456"),  # UK number
            ("+33612345678", "+33612345678"),  # France number
        ]

        for number, expected in valid_numbers:
            is_valid, normalized = validate_mobile_number(number)
            assert is_valid is True, f"Failed for: {number}"
            assert normalized == expected, f"Normalization failed for: {number}"

    def test_invalid_mobile_numbers(self):
        """Test that invalid mobile numbers are rejected."""
        invalid_numbers = [
            "123",  # Too short
            "not-a-number",
            "+1",  # Too short
            "1234567890",  # Missing country code
            "",
        ]

        for number in invalid_numbers:
            is_valid, normalized = validate_mobile_number(number)
            assert is_valid is False, f"Should fail for: {number}"
            assert normalized is None, f"Should return None for: {number}"


class TestDisposableEmailDetection:
    """Tests for disposable email detection."""

    def test_disposable_email_domains(self):
        """Test that known disposable domains are detected."""
        disposable_emails = [
            "user@tempmail.com",
            "test@guerrillamail.com",
            "fake@10minutemail.com",
        ]

        for email in disposable_emails:
            assert is_disposable_email(email) is True, f"Failed for: {email}"

    def test_legitimate_email_domains(self):
        """Test that legitimate domains are not flagged."""
        legitimate_emails = [
            "user@gmail.com",
            "test@outlook.com",
            "contact@company.com",
        ]

        for email in legitimate_emails:
            assert is_disposable_email(email) is False, f"Failed for: {email}"
