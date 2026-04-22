"""
Вспомогательные функции для бота
"""

import re
import json
from datetime import datetime, timedelta
from typing import Optional, Dict, Any
import asyncio


def validate_phone(phone: str) -> bool:
    """
    Проверяет корректность номера телефона (Россия)
    
    Args:
        phone: Номер телефона
    
    Returns:
        True если телефон корректный, иначе False
    """
    # Паттерн для русских номеров
    pattern = r'^\+?7?\d{10}$'
    clean_phone = phone.replace('-', '').replace('(', '').replace(')', '').replace(' ', '')
    return bool(re.match(pattern, clean_phone))


def format_phone(phone: str) -> str:
    """
    Форматирует номер телефона в стандартный вид
    
    Args:
        phone: Номер телефона
    
    Returns:
        Форматированный номер
    """
    digits = re.sub(r'[^\d+]', '', phone)
    
    if digits.startswith('+'):
        return digits
    
    if len(digits) == 11 and digits.startswith('7'):
        return '+' + digits
    
    if len(digits) == 10:
        return '+7' + digits
    
    return '+' + digits if not digits.startswith('+') else digits


def validate_email(email: str) -> bool:
    """
    Проверяет корректность email
    
    Args:
        email: Email адрес
    
    Returns:
        True если email корректный, иначе False
    """
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return bool(re.match(pattern, email))


def escape_html(text: str) -> str:
    """
    Экранирует HTML символы
    
    Args:
        text: Текст
    
    Returns:
        Экранированный текст
    """
    if not text:
        return ""
    return (str(text)
            .replace('&', '&amp;')
            .replace('<', '&lt;')
            .replace('>', '&gt;')
            .replace('"', '&quot;')
            .replace("'", '&#39;'))


def format_price(price: float, currency: str = "₽") -> str:
    """
    Форматирует цену
    
    Args:
        price: Цена
        currency: Валюта (по умолчанию рубль)
    
    Returns:
        Форматированная цена
    """
    return f"{int(price):,} {currency}".replace(',', ' ')


def truncate_text(text: str, max_length: int = 500, suffix: str = "...") -> str:
    """
    Обрезает текст до определённой длины
    
    Args:
        text: Текст
        max_length: Максимальная длина
        suffix: Суффикс при обрезании
    
    Returns:
        Обрезанный текст
    """
    if len(text) > max_length:
        return text[:max_length - len(suffix)] + suffix
    return text


def generate_request_id() -> str:
    """
    Генерирует уникальный ID для заявки
    
    Returns:
        ID заявки
    """
    return f"REQ_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}"


def get_countdown(end_date: str) -> Optional[str]:
    """
    Вычисляет оставшееся время до даты
    
    Args:
        end_date: Дата окончания (YYYY-MM-DD)
    
    Returns:
        Строка с оставшимся временем или None
    """
    try:
        end = datetime.strptime(end_date, '%Y-%m-%d')
        now = datetime.now()
        delta = end - now
        
        if delta.days < 0:
            return None
        
        if delta.days > 0:
            return f"осталось {delta.days} дн."
        else:
            return "заканчивается сегодня"
    except Exception:
        return None


def is_working_hours(now: Optional[datetime] = None) -> bool:
    """
    Проверяет находится ли указанное время в рабочих часах
    
    Args:
        now: Время для проверки (если None, используется текущее время)
    
    Returns:
        True если время в рабочих часах
    """
    if now is None:
        now = datetime.now()
    
    day_name = now.strftime('%A').lower()
    hour = now.hour
    
    # По умолчанию: пн-пт 10:00-19:00, сб-вс 11:00-18:00
    if day_name in ['monday', 'tuesday', 'wednesday', 'thursday', 'friday']:
        return 10 <= hour < 19
    else:  # Saturday, Sunday
        return 11 <= hour < 18


async def retry_with_backoff(
    func,
    max_attempts: int = 3,
    initial_delay: float = 1.0
):
    """
    Повторяет функцию с экспоненциальной задержкой
    
    Args:
        func: Асинхронная функция
        max_attempts: Максимальное количество попыток
        initial_delay: Начальная задержка в секундах
    
    Returns:
        Результат функции
    """
    for attempt in range(max_attempts):
        try:
            return await func()
        except Exception as e:
            if attempt == max_attempts - 1:
                raise
            delay = initial_delay * (2 ** attempt)
            await asyncio.sleep(delay)


def format_timestamp(timestamp: str) -> str:
    """
    Форматирует временную метку
    
    Args:
        timestamp: Временная метка (ISO format)
    
    Returns:
        Форматированная дата и время
    """
    try:
        dt = datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
        return dt.strftime('%d.%m.%Y %H:%M')
    except Exception:
        return timestamp


def dict_to_json_safe(data: Dict[str, Any]) -> str:
    """
    Безопасно преобразует словарь в JSON
    
    Args:
        data: Словарь
    
    Returns:
        JSON строка
    """
    try:
        return json.dumps(data, ensure_ascii=False, indent=2)
    except Exception:
        return "{}"
