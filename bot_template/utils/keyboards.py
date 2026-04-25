"""
Клавиатуры (Keyboards) для бота
"""

from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton, WebAppInfo
from typing import List, Dict, Optional
import os


def get_main_menu_keyboard() -> InlineKeyboardMarkup:
    """
    Создаёт главное меню
    
    Returns:
        InlineKeyboardMarkup с основными командами
    """
    buttons = [
        [InlineKeyboardButton(text="📋 Каталог", callback_data="catalog")],
        [InlineKeyboardButton(text="👤 Профиль", callback_data="profile")],
        [InlineKeyboardButton(text="❓ Справка", callback_data="help")],
    ]
    return InlineKeyboardMarkup(inline_keyboard=buttons)


def get_back_menu_keyboard() -> InlineKeyboardMarkup:
    """
    Создаёт кнопку назад
    
    Returns:
        InlineKeyboardMarkup с кнопкой назад
    """
    buttons = [
        [InlineKeyboardButton(text="← Назад", callback_data="back_to_menu")],
    ]
    return InlineKeyboardMarkup(inline_keyboard=buttons)


def get_admin_menu_keyboard() -> InlineKeyboardMarkup:
    """
    Создаёт админ-меню
    
    Returns:
        InlineKeyboardMarkup с админ-командами
    """
    buttons = [
        [InlineKeyboardButton(text="👥 Пользователи", callback_data="admin_users")],
        [InlineKeyboardButton(text="📊 Статистика", callback_data="admin_stats")],
        [InlineKeyboardButton(text="📢 Рассылка", callback_data="admin_broadcast")],
        [InlineKeyboardButton(text="⚙️ Настройки", callback_data="admin_settings")],
        [InlineKeyboardButton(text="← Назад", callback_data="back_to_menu")],
    ]
    return InlineKeyboardMarkup(inline_keyboard=buttons)


def get_confirm_keyboard(
    yes_text: str = "✅ Да",
    no_text: str = "❌ Нет",
    yes_callback: str = "confirm_yes",
    no_callback: str = "confirm_no"
) -> InlineKeyboardMarkup:
    """
    Создаёт клавиатуру подтверждения
    
    Args:
        yes_text: Текст кнопки "Да"
        no_text: Текст кнопки "Нет"
        yes_callback: Callback для кнопки "Да"
        no_callback: Callback для кнопки "Нет"
    
    Returns:
        InlineKeyboardMarkup с кнопками подтверждения
    """
    buttons = [
        [
            InlineKeyboardButton(text=yes_text, callback_data=yes_callback),
            InlineKeyboardButton(text=no_text, callback_data=no_callback),
        ]
    ]
    return InlineKeyboardMarkup(inline_keyboard=buttons)


def get_pagination_keyboard(
    current_page: int,
    total_pages: int,
    prefix: str = "page"
) -> InlineKeyboardMarkup:
    """
    Создаёт клавиатуру для пагинации
    
    Args:
        current_page: Текущая страница (1-based)
        total_pages: Всего страниц
        prefix: Префикс для callback_data
    
    Returns:
        InlineKeyboardMarkup с кнопками пагинации
    """
    buttons = []
    row = []
    
    if current_page > 1:
        row.append(InlineKeyboardButton(text="⬅️", callback_data=f"{prefix}_prev"))
    
    row.append(InlineKeyboardButton(text=f"{current_page}/{total_pages}", callback_data="noop"))
    
    if current_page < total_pages:
        row.append(InlineKeyboardButton(text="➡️", callback_data=f"{prefix}_next"))
    
    buttons.append(row)
    return InlineKeyboardMarkup(inline_keyboard=buttons)


def get_inline_keyboard_from_dict(
    items: Dict[str, str],
    callback_prefix: str = "item"
) -> InlineKeyboardMarkup:
    """
    Создаёт клавиатуру из словаря
    
    Args:
        items: Словарь {label: callback_data}
        callback_prefix: Префикс для callback_data
    
    Returns:
        InlineKeyboardMarkup с кнопками
    """
    buttons = []
    for label, callback in items.items():
        buttons.append([InlineKeyboardButton(text=label, callback_data=f"{callback_prefix}_{callback}")])
    
    return InlineKeyboardMarkup(inline_keyboard=buttons)


def get_inline_button_list(
    items: List[str],
    callback_prefix: str = "item",
    columns: int = 1
) -> InlineKeyboardMarkup:
    """
    Создаёт клавиатуру с кнопками из списка
    
    Args:
        items: Список элементов
        callback_prefix: Префикс для callback_data
        columns: Количество столбцов
    
    Returns:
        InlineKeyboardMarkup с кнопками
    """
    buttons = []
    row = []
    
    for idx, item in enumerate(items):
        row.append(InlineKeyboardButton(text=item, callback_data=f"{callback_prefix}_{idx}"))
        
        if (idx + 1) % columns == 0:
            buttons.append(row)
            row = []
    
    if row:
        buttons.append(row)
    
    return InlineKeyboardMarkup(inline_keyboard=buttons)


def get_reply_keyboard(
    buttons_text: List[str],
    one_time: bool = True,
    resize: bool = True
) -> ReplyKeyboardMarkup:
    """
    Создаёт обычную клавиатуру для ввода текста
    
    Args:
        buttons_text: Список текстов кнопок
        one_time: Скрыть клавиатуру после нажатия
        resize: Использовать минимальный размер
    
    Returns:
        ReplyKeyboardMarkup с кнопками
    """
    buttons = [[KeyboardButton(text=text)] for text in buttons_text]
    return ReplyKeyboardMarkup(keyboard=buttons, one_time_keyboard=one_time, resize_keyboard=resize)


def get_start_keyboard() -> InlineKeyboardMarkup:
    """
    Создаёт стартовую клавиатуру для новых пользователей
    
    Returns:
        InlineKeyboardMarkup с начальными опциями
    """
    buttons = [
        [InlineKeyboardButton(text="🚀 Начать", callback_data="start_now")],
        [InlineKeyboardButton(text="❓ Справка", callback_data="help")],
    ]
    return InlineKeyboardMarkup(inline_keyboard=buttons)


def get_empty_keyboard() -> InlineKeyboardMarkup:
    """
    Создаёт пустую клавиатуру (для удаления)
    
    Returns:
        Пустой InlineKeyboardMarkup
    """
    # Return an empty keyboard without empty rows
    return InlineKeyboardMarkup(inline_keyboard=[])


def get_mini_app_keyboard(user_id: Optional[int] = None) -> InlineKeyboardMarkup:
    """
    Создаёт клавиатуру с кнопкой открытия Mini App
    
    Args:
        user_id: ID пользователя для передачи в Mini App
    
    Returns:
        InlineKeyboardMarkup с кнопкой открытия Mini App
    """
    mini_app_url = os.getenv('MINI_APP_URL', 'http://localhost:5173')
    
    # Если передан user_id, добавляем его в параметры
    if user_id:
        mini_app_url = f"{mini_app_url}?user_id={user_id}"
    
    buttons = [
        [InlineKeyboardButton(
            text="🚀 Открыть конструктор",
            web_app=WebAppInfo(url=mini_app_url)
        )]
    ]
    return InlineKeyboardMarkup(inline_keyboard=buttons)
