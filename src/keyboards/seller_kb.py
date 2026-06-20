from aiogram.utils.keyboard import InlineKeyboardBuilder
from src.constants.games import SUPPORTED_GAMES, MATRESHKA_CATEGORIES


def sell_entry_kb():
    b = InlineKeyboardBuilder()
    b.button(text="🛍 Разместить товар", callback_data="sell:start")
    return b.as_markup()


def sell_games_kb():
    b = InlineKeyboardBuilder()
    for g in SUPPORTED_GAMES:
        b.button(text=g, callback_data=f"sell:game:{g}")
    b.button(text="❌ Отмена", callback_data="sell:cancel")
    b.adjust(2)
    return b.as_markup()


def matreshka_categories_kb():
    b = InlineKeyboardBuilder()
    for c in MATRESHKA_CATEGORIES:
        b.button(text=c.title(), callback_data=f"sell:cat:{c}")
    b.button(text="⬅️ Назад", callback_data="sell:back_games")
    return b.as_markup()


def simple_categories_kb(categories: list[str]):
    b = InlineKeyboardBuilder()
    for c in categories:
        b.button(text=c, callback_data=f"sell:cat:{c}")
    b.button(text="⬅️ Назад", callback_data="sell:back_games")
    b.adjust(2)
    return b.as_markup()


def confirm_listing_kb():
    b = InlineKeyboardBuilder()
    b.button(text="✅ Опубликовать", callback_data="sell:confirm")
    b.button(text="✏️ Изменить", callback_data="sell:edit")
    b.button(text="❌ Отмена", callback_data="sell:cancel")
    b.adjust(2)
    return b.as_markup()
