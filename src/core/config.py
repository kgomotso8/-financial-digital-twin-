import os
from collections.abc import Mapping
from typing import Optional

from dotenv import load_dotenv
from pydantic import BaseModel

load_dotenv()


class Settings(BaseModel):
    APP_NAME: str = "KGRINXT - Digital Twin for Financial Inclusion"
    APP_VERSION: str = "1.0.0"
    ENVIRONMENT: str = "production-af-south-1"
    AWS_REGION: str = "af-south-1"  # Cape Town Region for POPIA Residency
    MINIMUM_LIQUID_BUFFER_ZAR: float = 250.00
    MAX_SWEEP_PERCENT_LIMIT: float = 0.10  # 10% maximum
    TWO_FACTOR_TRIGGER_ZAR: float = 500.00
    DATABASE_URL: str = "sqlite:///./kgrinxt_data.db"
    JWT_SECRET_KEY: str = os.getenv("JWT_SECRET_KEY", "default-secret-change-me-in-production")
    DEFAULT_ADMIN_USER: Optional[str] = os.getenv("ADMIN_USER")
    DEFAULT_ADMIN_PASS: Optional[str] = os.getenv("ADMIN_PASS")
    WHATSAPP_WEBHOOK_SECRET: str = os.getenv("WHATSAPP_WEBHOOK_SECRET", "demo-webhook-secret")
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 15

settings = Settings()


def get_admin_credentials(
    streamlit_secrets: Optional[Mapping[str, str]] = None,
) -> tuple[Optional[str], Optional[str]]:
    """Prefer Streamlit Cloud secrets, falling back to local environment settings."""
    secrets = streamlit_secrets if streamlit_secrets is not None else {}
    return (
        secrets.get("ADMIN_USER") or settings.DEFAULT_ADMIN_USER,
        secrets.get("ADMIN_PASS") or settings.DEFAULT_ADMIN_PASS,
    )
