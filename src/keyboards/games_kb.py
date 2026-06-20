from aiogram.types import InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder
from src.constants.games import SUPPORTED_GAMES


def games_keyboard():
    builder = InlineKeyboardBuilder()
    for game in SUPPORTED_GAMES:
        builder.button(text=game, callback_data=f"game:{game}")
    # Registration button
    builder.button(text="📝 Регистрация", callback_data="reg:start")
    # Seller button
    builder.button(text="🛍 Разместить товар", callback_data="sell:start")
    builder.adjust(2)
    return builder.as_markup()
