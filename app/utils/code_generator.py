"""Code generation utilities."""

import secrets


def generate_invite_code() -> str:
    """
    Generate a cryptographically secure invite code.
    Uses URL-safe base64 encoding with 24 bytes (~144 bits of entropy).

    Returns:
        A secure random string suitable for invite codes
    """
    return secrets.token_urlsafe(24)


def generate_verification_code() -> str:
    """
    Generate a cryptographically secure 6-digit verification code.

    Returns:
        A 6-digit string (zero-padded if necessary)
    """
    return str(secrets.randbelow(1000000)).zfill(6)
