# Backend конфигурация

import os
from typing import List
from dotenv import load_dotenv

load_dotenv()

class Settings:
    """Основные настройки приложения"""
    
    DEBUG: bool
    ENVIRONMENT: str
    DATABASE_URL: str
    BOT_TOKEN: str
    SHOP_BOT_TOKEN: str
    JWT_SECRET: str
    JWT_ALGORITHM: str
    JWT_EXPIRATION_HOURS: int
    CORS_ORIGINS: List[str]
    YOOKASSA_SHOP_ID: str
    YOOKASSA_API_KEY: str
    YOOKASSA_RETURN_URL: str
    MINI_APP_URL: str
    FRONTEND_URL: str
    ADMIN_IDS: List[int]
    LOG_LEVEL: str
    
    def __init__(self) -> None:
        """Инициализация настроек"""
        # FastAPI
        self.DEBUG = os.getenv("DEBUG", "True").lower() == "true"
        self.ENVIRONMENT = os.getenv("ENVIRONMENT", "development")
        
        # Database
        self.DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./data.db")
        
        # Telegram
        self.BOT_TOKEN = os.getenv("BOT_TOKEN", "")
        self.SHOP_BOT_TOKEN = os.getenv("SHOP_BOT_TOKEN", "")
        
        # JWT
        jwt_secret = os.getenv("JWT_SECRET", "")
        if not jwt_secret:
            jwt_secret = "dev-secret-key-change-in-production"
            if self.ENVIRONMENT == "production":
                raise ValueError("JWT_SECRET must be set in production!")
        self.JWT_SECRET = jwt_secret
        
        self.JWT_ALGORITHM = "HS256"
        self.JWT_EXPIRATION_HOURS = 24
        
        # CORS
        cors_str = os.getenv("CORS_ORIGINS", "http://localhost:5173,http://localhost:3000")
        self.CORS_ORIGINS = [url.strip() for url in cors_str.split(",")]
        
        # ЮKassa
        self.YOOKASSA_SHOP_ID = os.getenv("YOOKASSA_SHOP_ID", "")
        self.YOOKASSA_API_KEY = os.getenv("YOOKASSA_API_KEY", "")
        self.YOOKASSA_RETURN_URL = os.getenv("YOOKASSA_RETURN_URL", "http://localhost:5173/payment/success")
        
        # Mini App
        self.MINI_APP_URL = os.getenv("MINI_APP_URL", "http://localhost:5173")
        self.FRONTEND_URL = os.getenv("FRONTEND_URL", "http://localhost:5173")
        
        # Admin
        admin_ids_env = os.getenv("ADMIN_IDS", "")
        self.ADMIN_IDS = []
        if admin_ids_env:
            try:
                self.ADMIN_IDS = [int(id_str.strip()) for id_str in admin_ids_env.split(",")]
            except (ValueError, AttributeError):
                self.ADMIN_IDS = []
        
        # Logging
        self.LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")

settings = Settings()
