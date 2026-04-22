#!/usr/bin/env python3
"""
╔══════════════════════════════════════════════════════════════════════════════╗
║                        ВИТРИНА-БОТ @YourShopBot                             ║
║                 Главная демонстрационная страница                            ║
║                                                                              ║
║  Этот бот служит входной точкой для клиентов. Он показывает информацию      ║
║  о сервисе и кнопку для открытия Mini App (конструктора ботов).            ║
╚══════════════════════════════════════════════════════════════════════════════╝
"""

import asyncio
import logging
import os
import sys
from pathlib import Path
from typing import Optional

from aiogram import Bot, Dispatcher, Router
from aiogram.types import (
    BotCommand, BotCommandScopeDefault, Message, InlineKeyboardMarkup,
    InlineKeyboardButton, CallbackQuery, WebAppInfo, MenuButtonWebApp
)
from aiogram.filters import Command
from dotenv import load_dotenv

# Загружаем переменные окружения
load_dotenv()

# ============ ЛОГИРОВАНИЕ ============

def setup_logger() -> logging.Logger:
    """Настраивает логирование"""
    log_dir = Path("logs")
    log_dir.mkdir(exist_ok=True)
    
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(log_dir / "shop_bot.log", encoding="utf-8"),
            logging.StreamHandler()
        ]
    )
    
    return logging.getLogger(__name__)

logger = setup_logger()

# ============ КОНФИГУРАЦИЯ ============

class ShopBotConfig:
    """Конфигурация витрины-бота"""
    
    # Основные настройки
    BOT_TOKEN: str = os.getenv('SHOP_BOT_TOKEN', '')
    MINI_APP_URL: str = os.getenv('MINI_APP_URL', 'https://yourshopbot.example.com')
    ADMIN_ID: int = int(os.getenv('ADMIN_ID', '123456789'))
    
    # Тексты
    WELCOME_TEXT = """
👋 <b>Добро пожаловать в Конструктор Telegram-ботов!</b>

Мы помогаем создавать профессиональные Telegram-боты для вашего бизнеса на основе 100+ готовых модулей.

<b>✨ Возможности:</b>
• 100+ модулей на любой случай
• Кастомизация под вашу нишу
• Интеграция с платежами (ЮKassa, Stripe)
• Поддержка и обновления

<b>🚀 Как это работает:</b>
1. Откройте конструктор ботов
2. Выберите нужные модули
3. Оплатите заказ
4. Получите готовый бот

Нажмите кнопку ниже, чтобы начать!
"""
    
    HELP_TEXT = """
❓ <b>Справка</b>

<b>Команды:</b>
/start — Главное меню
/help — Эта справка
/about — О сервисе
/contact — Контакты

<b>Вопросы?</b>
Напишите нам: support@yourshopbot.example.com
Или используйте форму в Mini App.
"""
    
    ABOUT_TEXT = """
ℹ️ <b>О сервисе</b>

<b>Что это?</b>
Это платформа для создания кастомных Telegram-ботов на основе готовых модулей.

<b>Для кого?</b>
Для малого и среднего бизнеса, которому нужна автоматизация.

<b>Стоимость:</b>
От 1500₽ за базовый бот до 50000₽ за полнофункциональное решение.

<b>Сроки разработки:</b>
Готовый бот за 5-10 минут после оплаты (автоматически).

<b>Поддержка:</b>
Мы оказываем техническую поддержку 24/7.
"""

# ============ ОБРАБОТЧИКИ ============

async def start_handler(message: Message) -> None:
    """Обработчик команды /start"""
    user_id = message.from_user.id
    first_name = message.from_user.first_name or "Пользователь"
    
    logger.info(f"Новый пользователь: {user_id} ({first_name})")
    
    # Создаём клавиатуру с кнопкой Web App
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(
                text="🚀 Открыть конструктор",
                web_app=WebAppInfo(url=ShopBotConfig.MINI_APP_URL)
            )
        ],
        [
            InlineKeyboardButton(text="❓ Справка", callback_data="help"),
            InlineKeyboardButton(text="ℹ️ О сервисе", callback_data="about"),
        ],
        [
            InlineKeyboardButton(text="📞 Контакты", callback_data="contact"),
        ],
    ])
    
    await message.answer(
        f"Привет, <b>{first_name}</b>!\n\n{ShopBotConfig.WELCOME_TEXT}",
        reply_markup=keyboard
    )


async def help_handler(message: Message) -> None:
    """Обработчик команды /help"""
    await message.answer(ShopBotConfig.HELP_TEXT)


async def about_handler(message: Message) -> None:
    """Обработчик команды /about"""
    await message.answer(ShopBotConfig.ABOUT_TEXT)


async def contact_handler(message: Message) -> None:
    """Обработчик команды /contact"""
    text = """
📞 <b>Свяжитесь с нами</b>

<b>Email:</b> support@yourshopbot.example.com
<b>Telegram:</b> @yourshopsupport
<b>Сайт:</b> https://yourshopbot.example.com

Мы ответим вам в течение 1 часа.
"""
    await message.answer(text)


async def help_callback(query: CallbackQuery) -> None:
    """Callback для справки"""
    await query.message.edit_text(ShopBotConfig.HELP_TEXT)
    await query.answer()


async def about_callback(query: CallbackQuery) -> None:
    """Callback для информации"""
    await query.message.edit_text(ShopBotConfig.ABOUT_TEXT)
    await query.answer()


async def contact_callback(query: CallbackQuery) -> None:
    """Callback для контактов"""
    text = """
📞 <b>Свяжитесь с нами</b>

<b>Email:</b> support@yourshopbot.example.com
<b>Telegram:</b> @yourshopsupport
<b>Сайт:</b> https://yourshopbot.example.com

Мы ответим вам в течение 1 часа.
"""
    await query.message.edit_text(text)
    await query.answer()


# ============ КОМАНДЫ ============

async def set_commands(bot: Bot) -> None:
    """Устанавливает список команд"""
    commands = [
        BotCommand(command="start", description="🏠 Главное меню"),
        BotCommand(command="help", description="❓ Справка"),
        BotCommand(command="about", description="ℹ️ О сервисе"),
        BotCommand(command="contact", description="📞 Контакты"),
    ]
    await bot.set_my_commands(commands, scope=BotCommandScopeDefault())
    logger.info("✅ Команды установлены")


async def set_menu_button(bot: Bot) -> None:
    """Устанавливает кнопку меню с Web App"""
    menu_button = MenuButtonWebApp(
        text="🚀 Конструктор",
        web_app=WebAppInfo(url=ShopBotConfig.MINI_APP_URL)
    )
    await bot.set_chat_menu_button(menu_button=menu_button)
    logger.info("✅ Кнопка меню установлена")


async def on_startup(bot: Bot) -> None:
    """Запускается при старте бота"""
    logger.info("=" * 80)
    logger.info("🤖 ВИТРИНА-БОТ @YourShopBot ЗАПУЩЕН!")
    logger.info(f"🌐 Mini App URL: {ShopBotConfig.MINI_APP_URL}")
    logger.info("=" * 80)
    
    await set_commands(bot)
    await set_menu_button(bot)


async def on_shutdown(bot: Bot) -> None:
    """Запускается при остановке бота"""
    logger.info("🛑 ВИТРИНА-БОТ ОСТАНОВЛЕН")


# ============ ОСНОВНАЯ ФУНКЦИЯ ============

async def main() -> None:
    """Главная функция запуска бота"""
    
    # Проверяем токен
    if not ShopBotConfig.BOT_TOKEN:
        logger.error("❌ SHOP_BOT_TOKEN не установлен!")
        sys.exit(1)
    
    # Создаём бота
    bot = Bot(token=ShopBotConfig.BOT_TOKEN, parse_mode="HTML")
    dp = Dispatcher()
    
    # Создаём router
    router = Router()
    
    # Регистрируем обработчики сообщений
    router.message.register(start_handler, Command("start"))
    router.message.register(help_handler, Command("help"))
    router.message.register(about_handler, Command("about"))
    router.message.register(contact_handler, Command("contact"))
    
    # Регистрируем обработчики callbacks
    from aiogram import F
    router.callback_query.register(help_callback, F.data == "help")
    router.callback_query.register(about_callback, F.data == "about")
    router.callback_query.register(contact_callback, F.data == "contact")
    
    # Подключаем router
    dp.include_router(router)
    
    # Запускаем бота
    try:
        await on_startup(bot)
        logger.info("🚀 Начинаем polling...")
        await dp.start_polling(bot, allowed_updates=dp.resolve_used_update_types())
    except KeyboardInterrupt:
        logger.info("⌨️ Бот остановлен пользователем")
        await on_shutdown(bot)
    except Exception as e:
        logger.error(f"❌ Критическая ошибка: {e}", exc_info=True)
        sys.exit(1)
    finally:
        await bot.session.close()


# ============ ТОЧКА ВХОДА ============

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n✖️ Бот остановлен")
        sys.exit(0)
