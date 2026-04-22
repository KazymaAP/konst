"""
МОДУЛЬ: Рейтинги и отзывы
Система отзывов и рейтинга
"""

from typing import Optional, Any
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from utils import get_back_menu_keyboard, get_inline_button_list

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


class ReviewStates(StatesGroup):
    """Состояния добавления отзыва"""
    rating = State()
    text = State()


RATINGS = {
    "⭐": 1,
    "⭐⭐": 2,
    "⭐⭐⭐": 3,
    "⭐⭐⭐⭐": 4,
    "⭐⭐⭐⭐⭐": 5,
}


@router.message(Command("reviews"))
async def show_reviews(message: Message):
    """Показывает отзывы"""
    user_id = message.from_user.id  # type: ignore[union-attr]
    
    # Получаем отзывы из хранилища
    reviews_data = await db.get_data("reviews", default=[])
    
    text = f"📝 <b>Отзывы о {config.BUSINESS_NAME}</b>\n\n"
    
    if reviews_data:
        for review in reviews_data[-5:]:  # Последние 5 отзывов
            text += f"★ {review.get('rating', '?')}/5\n"
            text += f"{review.get('text', '')}\n\n"
    else:
        text += "Отзывов пока нет. Будьте первым!\n\n"
    
    buttons = [
        [{"text": "✍️ Оставить отзыв", "callback": "review_add"}],
        [{"text": "← Назад", "callback": "back_to_menu"}],
    ]
    
    keyboard = get_inline_button_list(
        ["✍️ Оставить отзыв", "← Назад"],
        callback_prefix="reviews",
        columns=1
    )
    
    await message.answer(text, reply_markup=keyboard)
    await db.log_action(user_id, "reviews_viewed")


@router.callback_query(F.data == "reviews_0")
async def add_review(query: CallbackQuery, state: FSMContext):
    """Начинает процесс добавления отзыва"""
    text = "⭐ Выберите оценку:"
    keyboard = get_inline_button_list(list(RATINGS.keys()), callback_prefix="rating", columns=1)
    
    await query.message.edit_text(text, reply_markup=keyboard)  # type: ignore[union-attr]
    await query.answer()


@router.callback_query(F.data.startswith("rating_"))
async def select_rating(query: CallbackQuery, state: FSMContext):
    """Обрабатывает выбор рейтинга"""
    rating_idx = int(query.data.split("_")[1])
    rating_star = list(RATINGS.keys())[rating_idx]
    rating_value = RATINGS[rating_star]
    
    await state.update_data(rating=rating_value, rating_star=rating_star)
    
    await query.message.edit_text(  # type: ignore[union-attr]
        f"✍️ Вы выбрали: {rating_star}\n\nТеперь напишите ваш отзыв:"
    )
    await state.set_state(ReviewStates.text)
    await query.answer()


@router.message(ReviewStates.text)
async def save_review(message: Message, state: FSMContext):
    """Сохраняет отзыв"""
    data = await state.get_data()
    
    # Получаем существующие отзывы
    reviews_data = await db.get_data("reviews", default=[])
    
    # Добавляем новый отзыв
    new_review = {
        "rating": data['rating'],
        "text": message.text,
        "user": message.from_user.first_name,
    }
    reviews_data.append(new_review)
    
    # Сохраняем
    await db.set_data("reviews", reviews_data)
    await db.log_action(message.from_user.id, "review_added", {"rating": data['rating']})  # type: ignore[union-attr]
    
    await message.answer("✅ Спасибо за ваш отзыв!")
    await state.clear()
