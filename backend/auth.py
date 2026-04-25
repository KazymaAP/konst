"""JWT Authentication module for ModularBotBuilder"""

import jwt
import hmac
import hashlib
from datetime import datetime, timezone, timedelta
from typing import Dict, Optional
from fastapi import HTTPException
from config import settings
import logging

logger = logging.getLogger(__name__)


def create_token(user_id: int, telegram_id: int) -> str:
    """Create JWT token"""
    payload: Dict[str, object] = {
        'user_id': user_id,
        'telegram_id': telegram_id,
        'exp': datetime.now(timezone.utc) + timedelta(hours=settings.JWT_EXPIRATION_HOURS),
        'iat': datetime.now(timezone.utc)
    }
    return jwt.encode(payload, settings.JWT_SECRET, algorithm=settings.JWT_ALGORITHM)


def verify_token(token: str) -> Dict[str, object]:
    """Verify JWT token"""
    try:
        payload: Dict[str, object] = jwt.decode(token, settings.JWT_SECRET, algorithms=[settings.JWT_ALGORITHM])
        return payload
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token expired")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token")


def get_user_from_token(token: str) -> Dict[str, object]:
    """Get user info from token"""
    payload = verify_token(token)
    return payload


def verify_telegram_init_data(init_data: str) -> Optional[Dict[str, str]]:
    """
    Валидирует подпись initData от Telegram Web App
    
    Args:
        init_data: Строка инициализации от Telegram
    
    Returns:
        Словарь с данными или None если валидация не прошла
    """
    try:
        # Парсим initData
        params: Dict[str, str] = {}
        hash_value = None
        
        for item in init_data.split("&"):
            if "=" in item:
                key, value = item.split("=", 1)
                if key == "hash":
                    hash_value = value
                else:
                    params[key] = value
        
        if not hash_value:
            logger.warning("No hash in init data")
            return None
        
        # Формируем строку для проверки
        sorted_keys = sorted(params.keys())
        data_check_string = "\n".join(
            f"{k}={params[k]}" for k in sorted_keys
        )
        
        # Вычисляем HMAC-SHA256
        secret_key = hmac.new(
            b"WebAppData",
            settings.BOT_TOKEN.encode(),
            hashlib.sha256
        ).digest()
        
        computed_hash = hmac.new(
            secret_key,
            data_check_string.encode(),
            hashlib.sha256
        ).hexdigest()
        
        if computed_hash != hash_value:
            logger.warning(f"Hash mismatch: computed={computed_hash}, received={hash_value}")
            return None
        
        return params
    except Exception as e:
        logger.error(f"Init data validation error: {e}")
        return None
