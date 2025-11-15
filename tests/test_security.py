"""Unit tests for security utilities."""

import pytest
from app.utils import (
    hash_invite_code,
    verify_invite_code,
    hash_verification_code,
    verify_verification_code,
    generate_invite_code,
    generate_verification_code,
)


class TestInviteCodeHashing:
    """Tests for invite code hashing."""

    def test_hash_invite_code_produces_64_char_hex(self):
        """Test that hashing produces 64-character hex string (SHA256)."""
        code = "test-invite-code"
        hashed = hash_invite_code(code)

        assert len(hashed) == 64
        assert all(c in "0123456789abcdef" for c in hashed)

    def test_same_code_produces_same_hash(self):
        """Test that hashing is deterministic."""
        code = "test-invite-code"
        hash1 = hash_invite_code(code)
        hash2 = hash_invite_code(code)

        assert hash1 == hash2

    def test_different_codes_produce_different_hashes(self):
        """Test that different codes produce different hashes."""
        code1 = "test-invite-code-1"
        code2 = "test-invite-code-2"

        hash1 = hash_invite_code(code1)
        hash2 = hash_invite_code(code2)

        assert hash1 != hash2

    def test_verify_invite_code_with_valid_code(self):
        """Test verification with correct code."""
        original = "test-invite-code"
        hashed = hash_invite_code(original)

        assert verify_invite_code(original, hashed) is True

    def test_verify_invite_code_with_invalid_code(self):
        """Test verification with incorrect code."""
        original = "test-invite-code"
        hashed = hash_invite_code(original)

        assert verify_invite_code("wrong-code", hashed) is False

    def test_hash_is_not_reversible(self):
        """Test that hash cannot be reversed to original."""
        original = "test-invite-code"
        hashed = hash_invite_code(original)

        # Hash should not contain the original code
        assert original not in hashed


class TestVerificationCodeHashing:
    """Tests for verification code hashing."""

    def test_hash_verification_code_produces_bcrypt_hash(self):
        """Test that verification codes are hashed with bcrypt."""
        code = "123456"
        hashed = hash_verification_code(code)

        # Bcrypt hashes start with $2b$ and are 60 characters
        assert hashed.startswith("$2b$")
        assert len(hashed) == 60

    def test_same_code_produces_different_hashes(self):
        """Test that bcrypt produces different hashes (due to salt)."""
        code = "123456"
        hash1 = hash_verification_code(code)
        hash2 = hash_verification_code(code)

        # Bcrypt uses random salt, so hashes differ
        assert hash1 != hash2

    def test_verify_verification_code_with_valid_code(self):
        """Test verification with correct code."""
        original = "123456"
        hashed = hash_verification_code(original)

        assert verify_verification_code(original, hashed) is True

    def test_verify_verification_code_with_invalid_code(self):
        """Test verification with incorrect code."""
        original = "123456"
        hashed = hash_verification_code(original)

        assert verify_verification_code("654321", hashed) is False


class TestCodeGeneration:
    """Tests for code generation."""

    def test_generate_invite_code_produces_unique_codes(self):
        """Test that generated invite codes are unique."""
        codes = [generate_invite_code() for _ in range(100)]

        # All codes should be unique
        assert len(codes) == len(set(codes))

    def test_generate_invite_code_has_sufficient_entropy(self):
        """Test that invite codes are long enough (>= 24 characters)."""
        code = generate_invite_code()

        # token_urlsafe(24) produces ~32 characters
        assert len(code) >= 24

    def test_generate_verification_code_is_6_digits(self):
        """Test that verification codes are exactly 6 digits."""
        code = generate_verification_code()

        assert len(code) == 6
        assert code.isdigit()

    def test_generate_verification_code_is_zero_padded(self):
        """Test that verification codes are zero-padded."""
        # Generate many codes to likely get one starting with 0
        codes = [generate_verification_code() for _ in range(1000)]

        # At least some should start with 0
        assert any(code.startswith("0") for code in codes)

        # All should be 6 digits
        assert all(len(code) == 6 and code.isdigit() for code in codes)

    def test_generate_verification_code_produces_varied_codes(self):
        """Test that verification codes have good distribution."""
        codes = [generate_verification_code() for _ in range(100)]

        # Should have high uniqueness (not all the same)
        unique_codes = set(codes)
        assert len(unique_codes) > 90  # At least 90% unique
