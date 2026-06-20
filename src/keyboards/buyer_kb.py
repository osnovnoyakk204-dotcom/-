from aiogram.utils.keyboard import InlineKeyboardBuilder
from src.constants.games import SUPPORTED_GAMES, CATEGORIES


def buyer_games_kb():
    b = InlineKeyboardBuilder()
    for g in SUPPORTED_GAMES:
        b.button(text=g, callback_data=f"browse:game:{g}")
    b.button(text="❌ Отмена", callback_data="browse:cancel")
    b.adjust(2)
    return b.as_markup()


def buyer_categories_kb(game: str):
    cats = CATEGORIES.get(game, [])
    b = InlineKeyboardBuilder()
    for c in cats:
        b.button(text=c.title(), callback_data=f"browse:cat:{c}")
    b.button(text="⬅️ Назад", callback_data="browse:games")
    b.button(text="❌ Сбросить фильтры", callback_data="browse:reset")
    b.adjust(2)
    return b.as_markup()
