"""Application configuration using pydantic-settings."""

from typing import Optional
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8", case_sensitive=False
    )

    # Database
    database_url: str

    # Security
    hmac_pepper: str
    jwt_secret: str
    jwt_algorithm: str = "HS256"
    jwt_expiry_minutes: int = 30

    # Email (SMTP)
    smtp_host: str
    smtp_port: int
    smtp_username: str
    smtp_password: str
    smtp_from_name: str = "Pet Community"

    # SMS
    sms_provider: str = "simulated"
    twilio_account_sid: Optional[str] = None
    twilio_auth_token: Optional[str] = None
    twilio_from_number: Optional[str] = None

    # Application
    environment: str = "development"
    verification_code_expiry_minutes: int = 15
    max_verification_attempts: int = 3
    max_code_resends: int = 3

    # PBKDF2 Configuration
    pbkdf2_iterations: int = 100000
    pbkdf2_salt: bytes = b"petcommunity-invite-salt-v1"

    def model_post_init(self, __context) -> None:
        """Validate critical security settings after initialization."""
        if len(self.hmac_pepper) < 32:
            raise ValueError("HMAC_PEPPER must be at least 32 characters long")
        if len(self.jwt_secret) < 32:
            raise ValueError("JWT_SECRET must be at least 32 characters long")
        if self.sms_provider == "twilio" and not all(
            [self.twilio_account_sid, self.twilio_auth_token, self.twilio_from_number]
        ):
            raise ValueError(
                "Twilio credentials required when SMS_PROVIDER is 'twilio'"
            )


# Global settings instance
settings = Settings()
