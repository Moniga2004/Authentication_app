from pydantic import Field
from pydantic.aliases import AliasChoices
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """
    Application settings loaded from environment variables / .env file.
    pydantic-settings handles .env reading automatically — do NOT mix
    os.getenv() defaults here, they are evaluated before .env is loaded.
    """

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,   # DATABASE_URL == database_url
        extra="ignore",         # silently ignore unknown keys in .env
    )

    PROJECT_NAME: str = "SecureAuth OTP"

    DATABASE_URL: str = "postgresql://postgres:password@localhost:5432/auth_db"

    # .env may use SECRET_KEY or JWT_SECRET — both are accepted
    JWT_SECRET: str = Field(
        default="change-me-in-production",
        validation_alias=AliasChoices("JWT_SECRET", "SECRET_KEY"),
    )
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30

    # SMTP Settings
    SMTP_HOST: str = "smtp.gmail.com"
    SMTP_PORT: int = 587
    SMTP_USER: str = ""
    SMTP_PASSWORD: str = ""
    MAIL_FROM: str = "your-email@gmail.com"

    # Set to "smtp" to send real emails, "console" to just print them
    EMAIL_STRATEGY: str = "console"

    OTP_EXPIRE_MINUTES: int = 10


settings = Settings()
