#!/usr/bin/env python3
"""
╔══════════════════════════════════════════════════════════════════════════════╗
║              МОДУЛЬНЫЙ TELEGRAM БОТ - УНИВЕРСАЛЬНЫЙ ШАБЛОН v1.0            ║
║                     Динамическая загрузка модулей                            ║
║                                                                              ║
║  Этот бот автоматически загружает все модули из папки modules/ и создаёт   ║
║  полнофункциональное приложение на основе выбранных компонентов.           ║
╚══════════════════════════════════════════════════════════════════════════════╝
"""

import asyncio
import json
import time
import logging
import os
import sys
from pathlib import Path
from typing import Dict, Any, List
from importlib import import_module

from aiogram import Bot, Dispatcher, Router, F
from aiogram.types import BotCommand, BotCommandScopeDefault, Message
from aiogram.filters import Command
from dotenv import load_dotenv
import sys
BASE_DIR = Path(__file__).resolve().parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

# Загружаем переменные окружения
load_dotenv()

# Импортируем компоненты
from config import CONFIG
from utils import DatabaseManager

# ============ ЛОГИРОВАНИЕ ============

def setup_logger() -> logging.Logger:
    """Настраивает логирование"""
    log_level = getattr(logging, CONFIG.LOG_LEVEL.upper(), logging.INFO)
    
    # Создаём папку для логов
    log_dir = Path("logs")
    log_dir.mkdir(exist_ok=True)
    
    # Файловый обработчик
    file_handler = logging.FileHandler(log_dir / "bot.log", encoding="utf-8")
    file_handler.setLevel(log_level)
    file_formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    file_handler.setFormatter(file_formatter)
    
    # Консольный обработчик
    console_handler = logging.StreamHandler()
    console_handler.setLevel(log_level)
    console_formatter = logging.Formatter(
        '[%(levelname)s] %(message)s'
    )
    console_handler.setFormatter(console_formatter)
    
    # Корневой логгер
    logger = logging.getLogger()
    logger.setLevel(log_level)
    logger.addHandler(file_handler)
    logger.addHandler(console_handler)
    
    return logger

logger = setup_logger()

# ============ ГЛОБАЛЬНЫЕ ПЕРЕМЕННЫЕ ============

DB: 'DatabaseManager' = None  # type: ignore[assignment]
LOADED_MODULES: Dict[str, Any] = {}
LOADED_MODULE_TIMES: Dict[str, float] = {}
BOT_INSTANCE: 'Bot' = None  # type: ignore[assignment]

# ============ ЗАГРУЗКА МОДУЛЕЙ ============

def load_modules_from_folder(modules_dir: str = "modules") -> List[str]:
    """
    Динамически загружает все модули из папки
    
    Args:
        modules_dir: Путь к папке с модулями
    
    Returns:
        Список имён загруженных модулей
    """
    modules_path = Path(modules_dir)
    
    if not modules_path.exists():
        logger.warning(f"❌ Папка {modules_dir} не найдена!")
        return []
    
    # Убеждаемся, что папка - это пакет Python
    init_file = modules_path / "__init__.py"
    if not init_file.exists():
        init_file.write_text("")
    
    loaded = []
    failed = []
    
    # Ищем все .py файлы в папке
    for py_file in sorted(modules_path.glob("*.py")):
        module_name = py_file.stem
        
        # Пропускаем __init__.py
        if module_name == "__init__":
            continue
        # Фильтрация по списку включённых модулей
        # Если MODULES_ENABLED пустой, загружаем все модули.
        if CONFIG.MODULES_ENABLED:
            if module_name not in CONFIG.MODULES_ENABLED:
                logger.info(f"🔌 Пропущен модуль '{module_name}' - не включён в MODULES_ENABLED")
                continue
        
        try:
            # Импортируем модуль (с замером времени загрузки)
            t0 = time.perf_counter()
            module = import_module(f"modules.{module_name}")
            LOADED_MODULES[module_name] = module
            duration = time.perf_counter() - t0
            LOADED_MODULE_TIMES[module_name] = duration
            logger.info(f"✅ Модуль загружен: {module_name} (took {duration:.3f}s)")
            loaded.append(module_name)
        except Exception as e:
            logger.error(f"❌ Ошибка загрузки модуля {module_name}: {e}")
            failed.append(module_name)
    
    if failed:
        logger.warning(f"⚠️  Не удалось загрузить модули: {', '.join(failed)}")
    # Persist module load times for debugging/traceability
    try:
        logs_dir = Path("logs")
        logs_dir.mkdir(exist_ok=True)
        with open(logs_dir / "modules_loaded.json", "w", encoding="utf-8") as f:
            json.dump(LOADED_MODULE_TIMES, f, indent=2, ensure_ascii=False)
    except Exception as e:
        logger.error(f"❌ Failed to write modules_loaded.json: {e}")

    return loaded


def attach_module_routers(dp: Dispatcher) -> None:
    """
    Подключает routers из всех загруженных модулей к диспетчеру
    
    Args:
        dp: Dispatcher
    """
    for module_name, module in LOADED_MODULES.items():
        # Проверяем наличие router
        if hasattr(module, 'router'):
            try:
                router = getattr(module, 'router')
                dp.include_router(router)
                logger.info(f"✅ Router подключен: {module_name}")
            except Exception as e:
                logger.error(f"❌ Ошибка подключения router {module_name}: {e}")
        
        # Проверяем наличие функции инициализации
        if hasattr(module, 'init_module'):
            try:
                init_func = getattr(module, 'init_module', None)
                # Убедимся что это действительно функция
                if init_func and callable(init_func):
                    init_func(DB, CONFIG, BOT_INSTANCE)
                    logger.info(f"✅ Модуль инициализирован: {module_name}")
                else:
                    logger.warning(f"⚠️  init_module в {module_name} не является функцией")
            except Exception as e:
                logger.error(f"❌ Ошибка инициализации модуля {module_name}: {e}")


# ============ ОБРАБОТЧИКИ СОБЫТИЙ ============

async def set_default_commands(bot: Bot) -> None:
    """Устанавливает команды меню для пользователей"""
    commands = [
        BotCommand(command="start", description="🏠 Главное меню"),
        BotCommand(command="help", description="❓ Справка"),
        BotCommand(command="admin", description="⚙️ Админ-панель"),
    ]
    
    await bot.set_my_commands(commands, scope=BotCommandScopeDefault())
    logger.info("✅ Команды установлены")


async def on_startup(bot: Bot, dp: Dispatcher) -> None:
    """Запускается при старте бота"""
    logger.info("=" * 80)
    logger.info(f"🤖 БОТ '{CONFIG.BUSINESS_NAME}' ЗАПУЩЕН!")
    logger.info(f"📊 Загруженные модули: {', '.join(LOADED_MODULES.keys()) or 'нет'}")
    logger.info(f"⏰ Часовой пояс: {CONFIG.TIMEZONE}")
    logger.info("=" * 80)
    
    await set_default_commands(bot)


async def on_shutdown(bot: Bot, dp: Dispatcher) -> None:
    """Запускается при остановке бота"""
    logger.info("🛑 БОТ ОСТАНОВЛЕН")
    if DB:
        await DB.close()


# ============ ВСТРОЕННЫЕ ОБРАБОТЧИКИ ============

async def start_command_handler(message: Message) -> None:
    """Обработчик команды /start"""
    user_id = message.from_user.id
    
    try:
        db = DB
        # Добавляем пользователя в БД
        is_new = await db.add_user(
            user_id=user_id,
            username=message.from_user.username,
            first_name=message.from_user.first_name,
            last_name=message.from_user.last_name
        )
        
        # Логируем
        await db.log_action(user_id, "start", {"is_new": is_new})
        
        welcome_text = f"""
🏠 <b>Добро пожаловать в {CONFIG.BUSINESS_NAME}!</b>

Этот бот собран из набора модулей и готов к использованию.

Выберите команду из меню или введите /help для справки.
"""
        
        from utils import get_main_menu_keyboard
        await message.answer(welcome_text, reply_markup=get_main_menu_keyboard())
        
    except Exception as e:
        logger.error(f"Ошибка в start_command_handler: {e}", exc_info=True)
        await message.answer("⚠️ Произошла ошибка. Попробуйте позже.")


async def help_command_handler(message: Message) -> None:
    """Обработчик команды /help"""
    help_text = f"""
❓ <b>Справка</b>

Это — {CONFIG.BUSINESS_NAME}

<b>Доступные команды:</b>
/start — Главное меню
/help — Эта справка
/admin — Админ-панель (только для администраторов)

<b>Загруженные модули:</b>
{', '.join(LOADED_MODULES.keys()) if LOADED_MODULES else 'Нет модулей'}

По вопросам обращайтесь в поддержку.
"""
    await message.answer(help_text)


async def admin_command_handler(message: Message) -> None:
    """Обработчик команды /admin"""
    user_id = message.from_user.id
    db = DB
    
    if not CONFIG.is_admin(user_id):
        await message.answer("🔒 Доступ запрещён. Только администраторы.")
        return
    
    admin_text = f"""
⚙️ <b>Админ-панель</b>

Статистика:
- Пользователей: {await DB.get_user_count()}
- Загруженных модулей: {len(LOADED_MODULES)}

Для управления заказами и пользователями используйте Mini App.
"""
    
    from utils import get_admin_menu_keyboard
    await message.answer(admin_text, reply_markup=get_admin_menu_keyboard())


# ============ ОСНОВНАЯ ФУНКЦИЯ ============

async def main():
    """Главная функция запуска бота"""
    global DB, BOT_INSTANCE
    
    # Получаем токен
    bot_token = os.getenv("BOT_TOKEN")
    if not bot_token:
        logger.error("❌ BOT_TOKEN не установлен в .env файле!")
        sys.exit(1)
    
    # Инициализируем БД
    DB = DatabaseManager(db_path=CONFIG.DATABASE_PATH)
    await DB.init_db()
    logger.info("✅ База данных инициализирована")
    
    # Создаём экземпляр бота
    BOT_INSTANCE = Bot(token=bot_token, parse_mode=CONFIG.PARSE_MODE)
    dp = Dispatcher()
    
    # Загружаем модули
    logger.info("📦 Загрузка модулей...")
    loaded_modules = load_modules_from_folder("modules")
    logger.info(f"✅ Загружено модулей: {len(loaded_modules)}")
    
    # Подключаем routers из модулей
    attach_module_routers(dp)
    
    # Создаём встроенный router
    main_router = Router()
    
    # Регистрируем встроенные команды
    main_router.message.register(start_command_handler, Command("start"))
    main_router.message.register(help_command_handler, Command("help"))
    main_router.message.register(admin_command_handler, Command("admin"))
    
    # Подключаем встроенный router в начало (для приоритета)
    dp.include_router(main_router)
    
    # Запускаем бота
    try:
        await on_startup(BOT_INSTANCE, dp)
        logger.info(f"🚀 Начинаем polling на {CONFIG.POLLING_TIMEOUT}s timeout...")
        await dp.start_polling(BOT_INSTANCE, allowed_updates=dp.resolve_used_update_types())
    except KeyboardInterrupt:
        logger.info("⌨️ Бот остановлен пользователем")
        await on_shutdown(BOT_INSTANCE, dp)
    except Exception as e:
        logger.error(f"❌ Критическая ошибка: {e}", exc_info=True)
        sys.exit(1)
    finally:
        await BOT_INSTANCE.session.close()
        if DB:
            await DB.close()


# ============ ТОЧКА ВХОДА ============

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n✖️ Бот остановлен")
        sys.exit(0)
    except Exception as e:
        logger.error(f"Не удалось запустить бота: {e}", exc_info=True)
        sys.exit(1)
