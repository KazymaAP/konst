"""
Утилиты для бота
"""

from .helpers import (
    validate_phone,
    format_phone,
    validate_email,
    escape_html,
    format_price,
    truncate_text,
    generate_request_id,
    get_countdown,
    is_working_hours,
    retry_with_backoff,
    format_timestamp,
    dict_to_json_safe,
)

from .keyboards import (
    get_main_menu_keyboard,
    get_back_menu_keyboard,
    get_admin_menu_keyboard,
    get_confirm_keyboard,
    get_pagination_keyboard,
    get_inline_keyboard_from_dict,
    get_inline_button_list,
    get_reply_keyboard,
    get_start_keyboard,
    get_empty_keyboard,
    get_mini_app_keyboard,
)

from .db import DatabaseManager

__all__ = [
    # helpers
    'validate_phone',
    'format_phone',
    'validate_email',
    'escape_html',
    'format_price',
    'truncate_text',
    'generate_request_id',
    'get_countdown',
    'is_working_hours',
    'retry_with_backoff',
    'format_timestamp',
    'dict_to_json_safe',
    # keyboards
    'get_main_menu_keyboard',
    'get_back_menu_keyboard',
    'get_admin_menu_keyboard',
    'get_confirm_keyboard',
    'get_pagination_keyboard',
    'get_inline_keyboard_from_dict',
    'get_inline_button_list',
    'get_reply_keyboard',
    'get_start_keyboard',
    'get_empty_keyboard',
    'get_mini_app_keyboard',
    # db
    'DatabaseManager',
]
