"""
МОДУЛЬ: История заказов
Показывает историю заказов пользователя
"""

from typing import Optional, Any
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters import Command
from utils import get_back_menu_keyboard, format_timestamp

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


@router.message(Command("orders"))
async def show_orders(message: Message):
    """Показывает историю заказов пользователя"""
    user_id = message.from_user.id  # type: ignore[union-attr]
    
    # Получаем логи действий пользователя
    logs = await db.get_user_logs(user_id, limit=50)
    
    if not logs:
        await message.answer(
            "📭 У вас пока нет заказов.\n\n"
            "Выберите услугу из каталога: /catalog",
            reply_markup=get_back_menu_keyboard()
        )
        return
    
    text = f"📋 <b>Ваши заказы и действия</b>\n\n"
    
    for log in logs[-10:]:  # Показываем последние 10
        timestamp = format_timestamp(log['timestamp'])
        action = log['action']
        
        if action == "order_created":
            text += f"✅ <b>Заказ создан</b> — {timestamp}\n"
        elif action == "payment_completed":
            text += f"💰 <b>Платёж успешен</b> — {timestamp}\n"
        elif action == "catalog_viewed":
            text += f"📖 <b>Просмотр каталога</b> — {timestamp}\n"
        else:
            text += f"📌 <b>{action}</b> — {timestamp}\n"
    
    await message.answer(text, reply_markup=get_back_menu_keyboard())
    await db.log_action(user_id, "orders_viewed")


@router.callback_query(F.data == "orders")
async def orders_callback(query: CallbackQuery):
    """Callback для истории заказов"""
    await show_orders(query.message)
    await query.answer()
