"""
МОДУЛЬ: Каталог услуг
Показывает доступные услуги и их описания
"""

from typing import Optional, Any
import logging
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters import Command
from utils import get_inline_button_list, escape_html, format_price

router = Router()
logger = logging.getLogger(__name__)
db: Optional[Any] = None
config: Optional[Any] = None
bot: Optional[Any] = None


def init_module(database: Any, cfg: Any, bot_instance: Any) -> None:
    """Инициализирует модуль"""
    global db, config, bot
    db = database
    config = cfg
    bot = bot_instance


# ============ УСЛУГИ ============

SERVICES = {
    "Консультация": {"price": 1500, "duration": "30 мин", "description": "Первичная консультация"},
    "Стандартный пакет": {"price": 5000, "duration": "2 часа", "description": "Полное решение проблемы"},
    "Премиум пакет": {"price": 12000, "duration": "5 часов", "description": "Комплексная помощь с поддержкой"},
}


# ============ КОМАНДЫ ============

@router.message(Command("catalog"))
async def show_catalog(message: Message):
    """Показывает каталог услуг"""
    text = f"📋 <b>Каталог услуг {getattr(config, 'BUSINESS_NAME', 'My Service')}</b>\n\n"
    
    for idx, (name, details) in enumerate(SERVICES.items()):
        text += f"<b>{idx + 1}. {escape_html(name)}</b>\n"
        text += f"💰 {format_price(details['price'])}\n"
        text += f"⏱️ {details['duration']}\n"
        text += f"ℹ️ {escape_html(details['description'])}\n\n"
    
    keyboard = get_inline_button_list(
        list(SERVICES.keys()),
        callback_prefix="service",
        columns=1
    )
    
    await message.answer(text, reply_markup=keyboard)
    try:
        if db:
            await db.log_action(message.from_user.id, "catalog_viewed")  # type: ignore[union-attr]
    except Exception:
        pass


# ============ CALLBACKS ============

@router.callback_query(F.data.startswith("service_"))
async def select_service(query: CallbackQuery):
    """Обрабатывает выбор услуги"""
    data = getattr(query, 'data', '') or ''
    if not data or not data.startswith("service_"):
        return
    service_idx = int(data.split("_")[1])
    service_name = list(SERVICES.keys())[service_idx]
    service_info = SERVICES[service_name]
    
    text = f"""
<b>💼 {escape_html(service_name)}</b>

<b>Стоимость:</b> {format_price(service_info['price'])}
<b>Длительность:</b> {service_info['duration']}
<b>Описание:</b> {escape_html(service_info['description'])}

Нажмите /order для заказа этой услуги.
"""
    
    await query.message.edit_text(text)  # type: ignore[union-attr]
    await query.answer()
    try:
        if db:
            await db.log_action(query.from_user.id, "service_selected", {"service": service_name})
    except Exception:
        pass


@router.callback_query(F.data == "catalog")
async def catalog_callback(query: CallbackQuery):
    """Обработчик нажатия кнопки Каталог из главного меню"""
    try:
        # Повторно вывести каталог через встроенный обработчик
        # Сформируем текст и клавиатуру аналогично show_catalog
        text = f"📋 <b>Каталог услуг {getattr(config, 'BUSINESS_NAME', 'My Service')}</b>\n\n"
        for idx, (name, details) in enumerate(SERVICES.items()):
            text += f"<b>{idx + 1}. {escape_html(name)}</b>\n"
            text += f"💰 {format_price(details['price'])}\n"
            text += f"⏱️ {details['duration']}\n"
            text += f"ℹ️ {escape_html(details['description'])}\n\n"
        keyboard = get_inline_button_list(list(SERVICES.keys()), callback_prefix="service", columns=1)
        if query.message:
            await query.message.edit_text(text, reply_markup=keyboard)  # type: ignore[union-attr]
        await query.answer()
        try:
            if db:
                await db.log_action(query.from_user.id, "catalog_viewed")
        except Exception:
            pass
    except Exception as e:
        # Fallback: avoid crashing module during callbacks
        print(f"Catalog callback error: {e}")
