"""Security utilities for hashing and cryptographic operations."""

import hashlib
import hmac
from passlib.context import CryptContext
from app.config import settings

# Bcrypt context for verification codes
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_invite_code(original_code: str) -> str:
    """
    Hash an invite code using 3-step process:
    1. PBKDF2 with SHA256 (intermediate hash)
    2. HMAC-SHA256 with pepper (final hash)

    Args:
        original_code: The plaintext invite code

    Returns:
        Hexadecimal string of the final hash (64 characters)
    """
    # Step 1: PBKDF2 intermediate hash
    intermediate_hash = hashlib.pbkdf2_hmac(
        hash_name="sha256",
        password=original_code.encode("utf-8"),
        salt=settings.pbkdf2_salt,
        iterations=settings.pbkdf2_iterations,
    )

    # Step 2: HMAC-SHA256 final hash with pepper
    final_hash = hmac.new(
        key=settings.hmac_pepper.encode("utf-8"),
        msg=intermediate_hash,
        digestmod=hashlib.sha256,
    ).hexdigest()

    return final_hash


def verify_invite_code(original_code: str, hashed_code: str) -> bool:
    """
    Verify an invite code against its stored hash.

    Args:
        original_code: The plaintext invite code to verify
        hashed_code: The stored hash to compare against

    Returns:
        True if the code matches, False otherwise
    """
    computed_hash = hash_invite_code(original_code)
    return hmac.compare_digest(computed_hash, hashed_code)


def hash_verification_code(code: str) -> str:
    """
    Hash a verification code using bcrypt.

    Args:
        code: The plaintext verification code (6 digits)

    Returns:
        Bcrypt hash string
    """
    return pwd_context.hash(code)


def verify_verification_code(code: str, hashed_code: str) -> bool:
    """
    Verify a verification code against its bcrypt hash.

    Args:
        code: The plaintext verification code
        hashed_code: The stored bcrypt hash

    Returns:
        True if the code matches, False otherwise
    """
    return pwd_context.verify(code, hashed_code)
