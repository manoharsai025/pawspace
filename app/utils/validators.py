"""Validation utilities for email and phone numbers."""

import re
from typing import Optional
import phonenumbers
from phonenumbers import NumberParseException


def validate_email(email: str) -> bool:
    """
    Validate email format using regex.

    Args:
        email: Email address to validate

    Returns:
        True if valid, False otherwise
    """
    pattern = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"
    return bool(re.match(pattern, email))


def validate_mobile_number(mobile: str) -> tuple[bool, Optional[str]]:
    """
    Validate and normalize mobile number using phonenumbers library.
    Accepts international format (E.164 recommended).

    Args:
        mobile: Mobile number to validate

    Returns:
        Tuple of (is_valid, normalized_number)
        normalized_number is in E.164 format if valid, None otherwise
    """
    try:
        # Parse the number (None means it should include country code)
        parsed = phonenumbers.parse(mobile, None)

        # Check if it's a possible number (more lenient than is_valid_number)
        if not phonenumbers.is_possible_number(parsed):
            return False, None

        # Return normalized E.164 format
        normalized = phonenumbers.format_number(
            parsed, phonenumbers.PhoneNumberFormat.E164
        )
        return True, normalized

    except NumberParseException:
        # If parsing fails, check if it's already in E.164 format
        if mobile.startswith('+') and len(mobile) >= 10 and mobile[1:].isdigit():
            return True, mobile
        return False, None


def is_disposable_email(email: str) -> bool:
    """
    Check if email is from a known disposable email provider.
    This is a basic implementation - can be expanded with a comprehensive list.

    Args:
        email: Email address to check

    Returns:
        True if disposable, False otherwise
    """
    disposable_domains = {
        "tempmail.com",
        "throwaway.email",
        "guerrillamail.com",
        "10minutemail.com",
        "mailinator.com",
        "trashmail.com",
        "temp-mail.org",
    }

    domain = email.split("@")[-1].lower()
    return domain in disposable_domains
