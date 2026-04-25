"""
Конфигурация шаблона бота
Этот файл содержит настройки бота и может редактироваться через админ-панель Mini App
"""

import os
from pathlib import Path
from typing import Dict, List, Any
from dotenv import load_dotenv

load_dotenv()

class Config:
    """Основная конфигурация бота"""
    
    # Основные настройки
    BOT_TOKEN: str = os.getenv('BOT_TOKEN', 'YOUR_BOT_TOKEN')
    BUSINESS_NAME: str = os.getenv('BUSINESS_NAME', 'My Service')
    BUSINESS_DESCRIPTION: str = 'Профессиональный Telegram-бот для вашего бизнеса'
    
    # Администраторы
    ADMIN_IDS: List[int] = list(map(int, os.getenv('ADMIN_IDS', '123456789').split(',')))
    
    # База данных - используем абсолютный путь
    DATABASE_PATH: str = os.getenv(
        'DATABASE_PATH',
        str(Path(__file__).parent / 'data' / 'bot.db')
    )
    
    # Логирование
    LOG_LEVEL: str = os.getenv('LOG_LEVEL', 'INFO')
    LOG_FILE: str = 'logs/bot.log'
    
    # Timezone
    TIMEZONE: str = os.getenv('TIMEZONE', 'Europe/Moscow')
    
    # Polling
    POLLING_TIMEOUT: int = int(os.getenv('POLLING_TIMEOUT', '30'))
    
    # API настройки
    PARSE_MODE: str = 'HTML'  # HTML или Markdown
    RETRY_ATTEMPTS: int = 3
    RETRY_DELAY: float = 1.0
    
    # Текстовые сообщения (могут редактироваться через админ-панель)
    MESSAGES: Dict[str, str] = {
        'welcome': '👋 Добро пожаловать! Выберите интересующий раздел.',
        'help': '❓ Справка по использованию бота',
        'menu': '📋 Главное меню',
        'back': '← Назад',
        'cancel': '❌ Отмена',
        'error': '⚠️ Произошла ошибка. Попробуйте позже.',
        'admin_panel': '⚙️ Администраторская панель',
        'access_denied': '🔒 Доступ запрещён. Только администраторы.',
    }
    
    # Кнопки главного меню
    MAIN_MENU_BUTTONS: List[Dict[str, str]] = [
        {'text': '📋 Каталог', 'callback': 'catalog'},
        {'text': '👤 Профиль', 'callback': 'profile'},
        {'text': '❓ Справка', 'callback': 'help'},
    ]
    
    # Настройки модулей
    MODULES_ENABLED: List[str] = []  # Может быть заполнено через ENV MODULES_ENABLED
    # Поддержка ENV: MODULES_ENABLED="01_catalog,02_history"
    _ENV_MODULES_ENABLED = os.getenv('MODULES_ENABLED')
    if _ENV_MODULES_ENABLED:
        MODULES_ENABLED = [m.strip() for m in _ENV_MODULES_ENABLED.split(',') if m.strip()]
    MODULES_CONFIG: Dict[str, Any] = {}  # Конфигурация для каждого модуля
    
    # Данные о компании/мастере (если применимо)
    COMPANY: Dict[str, Any] = {
        'name': os.getenv('BUSINESS_NAME', 'My Service'),
        'description': 'Профессиональный сервис',
        'phone': '+7 (999) 999-99-99',
        'email': 'contact@example.com',
        'website': 'https://example.com',
        'address': 'г. Москва',
        'working_hours': '10:00 - 19:00',
        'logo_url': None,
    }
    
    # Настройки хранилища данных
    STORAGE_CONFIG: Dict[str, Any] = {
        'type': 'sqlite',  # sqlite или memory
        'path': DATABASE_PATH,
        'timeout': 30,
    }
    
    # Кэширование
    CACHE_TTL_SECONDS: int = 3600  # 1 час
    
    # Настройки API интеграций (если требуются)
    INTEGRATIONS: Dict[str, Any] = {
        'yookassa': {
            'enabled': False,
            'shop_id': '',
            'api_key': '',
        },
    }
    
    @classmethod
    def get(cls, key: str, default: Any = None) -> Any:
        """
        Получить значение конфигурации
        
        Args:
            key: Ключ конфигурации
            default: Значение по умолчанию
            
        Returns:
            Значение конфигурации
        """
        return getattr(cls, key, default)
    
    @classmethod
    def is_admin(cls, user_id: int) -> bool:
        """Проверить, является ли пользователь администратором"""
        return user_id in cls.ADMIN_IDS
    
    @classmethod
    def is_module_enabled(cls, module_name: str) -> bool:
        """Проверить, включен ли модуль"""
        return module_name in cls.MODULES_ENABLED


# Экспортируем конфиг как синглтон
CONFIG = Config()
