"""
МОДУЛЬ: Профиль пользователя
Показывает информацию о профиле
"""

from typing import Optional, Any
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery, FSInputFile
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from utils import get_back_menu_keyboard, escape_html, format_timestamp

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


class ProfileStates(StatesGroup):
    """Состояния редактирования профиля"""
    editing_name = State()
    editing_phone = State()


@router.message(Command("profile"))
async def show_profile(message: Message):
    """Показывает профиль пользователя"""
    user_id = message.from_user.id  # type: ignore[union-attr]
    
    # Получаем данные пользователя
    user = await db.get_user(user_id)
    
    if not user:
        await message.answer("❌ Ошибка загрузки профиля")
        return
    
    first_name = escape_html(user['first_name'] or "Не указано")
    last_name = escape_html(user['last_name'] or "Не указано")
    username = escape_html(user['username'] or "Не указано")
    created_at = format_timestamp(user['created_at'])
    last_seen = format_timestamp(user['last_seen'])
    
    text = f"""
👤 <b>Ваш профиль</b>

<b>Имя:</b> {first_name} {last_name}
<b>Username:</b> @{username}
<b>Telegram ID:</b> <code>{user_id}</code>

<b>Дата регистрации:</b> {created_at}
<b>Последний визит:</b> {last_seen}
"""
    
    await message.answer(text, reply_markup=get_back_menu_keyboard())
    await db.log_action(user_id, "profile_viewed")


@router.callback_query(F.data == "profile")
async def profile_callback(query: CallbackQuery):
    """Callback для профиля"""
    await show_profile(query.message)
    await query.answer()
