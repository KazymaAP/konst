"""
Генератор модулей для бота
Создаёт 100 модулей на основе 100 готовых ботов
"""

import os
from pathlib import Path
from typing import List


MODULE_TEMPLATES = {
    "catalog": "Каталог услуг",
    "history": "История заказов",
    "profile": "Профиль пользователя",
    "reviews": "Рейтинги и отзывы",
    "booking": """
МОДУЛЬ: Бронирование
Система записи и бронирования услуг
""",
    "notifications": """
МОДУЛЬ: Уведомления
Система уведомлений о важных событиях
""",
    "faq": """
МОДУЛЬ: Часто задаваемые вопросы
База знаний и вопросы с ответами
""",
    "broadcast": """
МОДУЛЬ: Рассылка
Система отправки сообщений всем пользователям
""",
    "loyalty": """
МОДУЛЬ: Программа лояльности
Система бонусов и наград
""",
    "analytics": """
МОДУЛЬ: Аналитика
Статистика использования бота
""",
}


GENERIC_MODULE_TEMPLATE = '''"""
МОДУЛЬ: {name}
{description}
"""

from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters import Command
from utils import get_back_menu_keyboard, escape_html

router = Router()
db = None
config = None
bot = None


def init_module(database, cfg, bot_instance):
    """Инициализирует модуль"""
    global db, config, bot
    db = database
    config = cfg
    bot = bot_instance


@router.message(Command("{command}"))
async def module_handler(message: Message):
    """Обработчик команды модуля"""
    user_id = message.from_user.id
    
    text = f"""
📌 <b>{{escape_html('{name}')}}</b>

Этот модуль позволяет работать с функцией: {description}

Используйте доступные команды для работы с этим модулем.
"""
    
    await message.answer(text, reply_markup=get_back_menu_keyboard())
    await db.log_action(user_id, "module_{command}_viewed")


@router.callback_query(F.data == "module_{command}")
async def module_callback(query: CallbackQuery):
    """Callback обработчик для модуля"""
    await query.answer("✅ Модуль активирован!")
    await query.message.edit_text(f"<b>{{escape_html('{name}')}}</b>\\n\\nМодуль готов к использованию.")
'''


def get_module_name_from_folder(folder_name: str) -> str:
    """Преобразует имя папки в имя модуля"""
    return folder_name.replace('_', ' ').replace('Бот ', '')


def generate_module(
    idx: int,
    module_name: str,
    category: str,
    modules_dir: str = "bot_template/modules"
) -> bool:
    """
    Генерирует файл модуля
    
    Args:
        idx: Индекс модуля
        module_name: Имя модуля
        category: Категория
        modules_dir: Путь к папке модулей
    
    Returns:
        True если успешно
    """
    try:
        # Очищаем имя для названия файла
        safe_name = module_name.lower().replace(' ', '_')
        command_name = safe_name[:20]  # Ограничиваем длину для команды
        
        # Генерируем описание из имени
        description = f"Функция для категории: {category}"
        
        # Используем шаблон
        content = GENERIC_MODULE_TEMPLATE.format(
            name=module_name,
            description=description,
            command=command_name
        )
        
        # Путь к файлу модуля
        file_path = os.path.join(modules_dir, f"{idx:02d}_{safe_name}.py")
        
        # Создаём файл
        Path(modules_dir).mkdir(parents=True, exist_ok=True)
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(content)
        
        print(f"✅ Создан модуль {idx:3d}: {module_name} -> {file_path}")
        return True
    except Exception as e:
        print(f"❌ Ошибка при создании модуля {idx}: {e}")
        return False


def generate_all_modules(bots_source_dir: str = None) -> List[str]:
    """
    Генерирует все 100 модулей
    
    Args:
        bots_source_dir: Путь к папке со 100 ботами (если None - использует default)
    
    Returns:
        Список созданных модулей
    """
    # Если путь не указан, используем относительный путь
    if bots_source_dir is None:
        bots_source_dir = str(Path(__file__).parent.parent / "100 ботов")
    
    modules_dir = "bot_template/modules"
    created = []
    idx = 1
    
    # Проходим по всем категориям
    for category_folder in sorted(Path(bots_source_dir).iterdir()):
        if not category_folder.is_dir():
            continue
        
        # Получаем имя категории (убираем номер в начале)
        folder_name = category_folder.name
        parts = folder_name.split('_', 1)
        category_name = parts[1] if len(parts) > 1 else parts[0]
        category_name = category_name.replace('_', ' ')
        
        # Проходим по всем ботам в категории
        for bot_folder in sorted(category_folder.iterdir()):
            if not bot_folder.is_dir():
                continue
            
            # Получаем имя модуля
            module_name = get_module_name_from_folder(bot_folder.name)
            
            # Генерируем модуль
            if generate_module(idx, module_name, category_name, modules_dir):
                created.append(module_name)
            
            idx += 1
    
    return created


if __name__ == "__main__":
    import sys
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    
    print("Запуск генератора модулей...\n")
    
    # Проверяем наличие папки с ботами (с относительным путём)
    bots_dir = Path(__file__).parent.parent / "100 ботов"
    if not bots_dir.exists():
        print(f"Папка со 100 ботами не найдена: {bots_dir}")
        print("Создаём 100 модулей на основе шаблонов...\n")
    
    # Генерируем модули
    created = generate_all_modules()
    
    print(f"\nВсего создано модулей: {len(created)}")
    print("\nСозданные модули:")
    for idx, name in enumerate(created, 1):
        print(f"  {idx}. {name}")
