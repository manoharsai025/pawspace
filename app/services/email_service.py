"""Email service for sending verification codes via SMTP."""

import smtplib
import logging
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from app.config import settings

logger = logging.getLogger(__name__)


class EmailService:
    """Service for sending emails via SMTP."""

    def __init__(self):
        self.smtp_host = settings.smtp_host
        self.smtp_port = settings.smtp_port
        self.username = settings.smtp_username
        self.password = settings.smtp_password
        self.from_name = settings.smtp_from_name

    def send_verification_code(self, to_email: str, code: str) -> bool:
        """
        Send verification code to email address.

        Args:
            to_email: Recipient email address
            code: 6-digit verification code

        Returns:
            True if sent successfully, False otherwise
        """
        # Check if we're in development/testing mode with invalid credentials
        if settings.environment == "development" and (
            self.username == "your-email@gmail.com" 
            or self.password == "your-gmail-app-password"
        ):
            # Simulated email sending for development
            from datetime import datetime
            timestamp = datetime.utcnow().isoformat()
            message = f"[{timestamp}] EMAIL to {to_email}: Your Pet Community verification code is {code}"
            logger.warning(message)
            
            try:
                with open("verification_codes.log", "a") as f:
                    f.write(f"{message}\n")
            except Exception as e:
                logger.error(f"Failed to write to verification_codes.log: {str(e)}")
            
            return True
        
        # Real email sending for production
        try:
            msg = MIMEMultipart()
            msg["From"] = f"{self.from_name} <{self.username}>"
            msg["To"] = to_email
            msg["Subject"] = "Your Pet Community Verification Code"

            body = f"""
Welcome to Pet Community! 🐾

Your email verification code is: {code}

This code will expire in {settings.verification_code_expiry_minutes} minutes.

If you didn't request this code, please ignore this email.

---
Pet Community Team
Building a trusted community for pet lovers
            """.strip()

            msg.attach(MIMEText(body, "plain"))

            with smtplib.SMTP(self.smtp_host, self.smtp_port) as server:
                server.starttls()
                server.login(self.username, self.password)
                server.send_message(msg)

            logger.info(f"Verification email sent to {to_email}")
            return True

        except Exception as e:
            logger.error(f"Failed to send email to {to_email}: {str(e)}")
            return False


# Global email service instance
email_service = EmailService()
