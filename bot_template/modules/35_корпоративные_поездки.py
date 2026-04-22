"""
МОДУЛЬ: Корпоративные поездки
Функция для категории: Такси и доставка
"""

from typing import Optional, Any
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters import Command
from utils import get_back_menu_keyboard, escape_html

router = Router()
db: Optional[Any] = None
config: Optional[Any] = None
bot: Optional[Any] = None


def init_module(database: Any, cfg: Any, bot_instance: Any) -> None:
    """Инициализирует модуль"""
    global db, config, bot
    db = database
    config = cfg
    bot = bot_instance


@router.message(Command("корпоративные_поездк"))
async def module_handler(message: Message):
    """Обработчик команды модуля"""
    user_id = message.from_user.id  # type: ignore[union-attr]
    
    text = f"""
📌 <b>{escape_html('Корпоративные поездки')}</b>

Этот модуль позволяет работать с функцией: Функция для категории: Такси и доставка

Используйте доступные команды для работы с этим модулем.
"""
    
    await message.answer(text, reply_markup=get_back_menu_keyboard())
    await db.log_action(user_id, "module_корпоративные_поездк_viewed")


@router.callback_query(F.data == "module_корпоративные_поездк")
async def module_callback(query: CallbackQuery):
    """Callback обработчик для модуля"""
    await query.answer("✅ Модуль активирован!")
    await query.message.edit_text(f"<b>{escape_html('Корпоративные поездки')}</b>\n\nМодуль готов к использованию.")  # type: ignore[union-attr]
