import os
from typing import List

class Settings:
    # JWT settings
    JWT_SECRET = os.getenv("JWT_SECRET", "dev_jwt_secret_change_in_production")
    JWT_ALGORITHM = "HS256"
    JWT_EXPIRATION_HOURS = int(os.getenv("JWT_EXPIRATION_HOURS", "24"))

    # Frontend url for referral links
    FRONTEND_URL = os.getenv("FRONTEND_URL", "http://localhost:3000")

    # Telegram Bot token
    BOT_TOKEN = os.getenv("BOT_TOKEN", "")

    # YooKassa settings (optional for local run)
    YOOKASSA_SHOP_ID = os.getenv("YOOKASSA_SHOP_ID", "")
    YOOKASSA_API_KEY = os.getenv("YOOKASSA_API_KEY", "")

    # Debug flag for uvicorn reload
    DEBUG = os.getenv("DEBUG", "True").lower() in ("true", "1", "yes")
    # Logging and DB
    LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
    DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///db.sqlite3")
    
    # CORS - restrict to specific origins
    CORS_ORIGINS: List[str] = []
    _cors_env = os.getenv("CORS_ORIGINS", "http://localhost:3000,http://localhost:5173")
    if _cors_env:
        CORS_ORIGINS = [origin.strip() for origin in _cors_env.split(",")]
    
    # Rate limiting
    RATE_LIMIT_ENABLED = os.getenv("RATE_LIMIT_ENABLED", "True").lower() in ("true", "1", "yes")
    RATE_LIMIT_REQUESTS = int(os.getenv("RATE_LIMIT_REQUESTS", "100"))
    RATE_LIMIT_PERIOD = int(os.getenv("RATE_LIMIT_PERIOD", "60"))  # seconds

# Singleton-like access used by the codebase
settings = Settings()
