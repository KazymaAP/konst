"""
ШАБЛОН МОДУЛЯ
Копируйте и переименуйте этот файл для создания нового модуля
"""

from typing import Optional, Any
from aiogram import Router, Bot, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters import Command

# ============ ИНИЦИАЛИЗАЦИЯ МОДУЛЯ ============

router = Router()
db: Optional[Any] = None
config: Optional[Any] = None
bot: Optional[Bot] = None


def init_module(database: Any, cfg: Any, bot_instance: Bot) -> None:
    """
    Инициализирует модуль при запуске бота
    
    Args:
        database: DatabaseManager
        cfg: Config
        bot_instance: Bot
    """
    global db, config, bot
    db = database
    config = cfg
    bot = bot_instance


# ============ ОБРАБОТЧИКИ СООБЩЕНИЙ ============

@router.message(Command("module_command"))
async def module_command(message: Message) -> None:
    """Пример обработчика команды"""
    await message.answer("👋 Это обработчик из модуля!")


@router.message(F.text == "Текст кнопки")
async def handle_button_text(message: Message) -> None:
    """Пример обработчика текста"""
    await message.answer("✅ Вы нажали на кнопку!")


# ============ ОБРАБОТЧИКИ CALLBACK ============

@router.callback_query(F.data == "module_callback")
async def module_callback(query: CallbackQuery) -> None:
    """Пример обработчика callback"""
    await query.answer("✅ Callback обработан!")
    if query.message:
        await query.message.edit_text("Текст обновлён!")  # type: ignore[union-attr]


# ============ ВСПОМОГАТЕЛЬНЫЕ ФУНКЦИИ ============

async def module_function() -> None:
    """Вспомогательная функция модуля"""
    pass
