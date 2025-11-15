"""SMS service for sending verification codes."""

import logging
from datetime import datetime
from app.config import settings

logger = logging.getLogger(__name__)


class SMSService:
    """Service for sending SMS messages."""

    def __init__(self):
        self.provider = settings.sms_provider
        self.twilio_sid = settings.twilio_account_sid
        self.twilio_token = settings.twilio_auth_token
        self.twilio_from = settings.twilio_from_number

    def send_verification_code(self, to_mobile: str, code: str) -> bool:
        """
        Send verification code to mobile number.

        Args:
            to_mobile: Recipient mobile number (E.164 format)
            code: 6-digit verification code

        Returns:
            True if sent successfully, False otherwise
        """
        if self.provider == "simulated":
            return self._send_simulated(to_mobile, code)
        elif self.provider == "twilio":
            return self._send_twilio(to_mobile, code)
        else:
            logger.error(f"Unknown SMS provider: {self.provider}")
            return False

    def _send_simulated(self, to_mobile: str, code: str) -> bool:
        """
        Simulate SMS sending by logging to console and file.

        Args:
            to_mobile: Recipient mobile number
            code: Verification code

        Returns:
            Always True (simulated success)
        """
        timestamp = datetime.utcnow().isoformat()
        message = f"[{timestamp}] SMS to {to_mobile}: Your Pet Community verification code is {code}"

        # Log to console
        logger.warning(message)

        # Log to file for easy access during development
        try:
            with open("verification_codes.log", "a") as f:
                f.write(f"{message}\n")
        except Exception as e:
            logger.error(f"Failed to write to verification_codes.log: {str(e)}")

        return True

    def _send_twilio(self, to_mobile: str, code: str) -> bool:
        """
        Send SMS via Twilio.

        Args:
            to_mobile: Recipient mobile number (E.164 format)
            code: Verification code

        Returns:
            True if sent successfully, False otherwise
        """
        try:
            from twilio.rest import Client

            client = Client(self.twilio_sid, self.twilio_token)

            message = client.messages.create(
                body=f"Your Pet Community verification code is: {code}\n\nThis code expires in {settings.verification_code_expiry_minutes} minutes.",
                from_=self.twilio_from,
                to=to_mobile,
            )

            logger.info(f"SMS sent to {to_mobile} via Twilio (SID: {message.sid})")
            return True

        except ImportError:
            logger.error("Twilio SDK not installed. Run: pip install twilio==8.11.0")
            return False
        except Exception as e:
            logger.error(f"Failed to send SMS to {to_mobile} via Twilio: {str(e)}")
            return False


# Global SMS service instance
sms_service = SMSService()
