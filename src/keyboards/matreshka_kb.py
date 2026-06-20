from aiogram.utils.keyboard import InlineKeyboardBuilder
from src.constants.games import MATRESHKA_CATEGORIES


def matreshka_categories_keyboard():
    builder = InlineKeyboardBuilder()
    for cat in MATRESHKA_CATEGORIES:
        builder.button(text=cat.title(), callback_data=f"mtr:{cat}")
    builder.button(text="Назад", callback_data="back:games")
    builder.adjust(2)
    return builder.as_markup()
