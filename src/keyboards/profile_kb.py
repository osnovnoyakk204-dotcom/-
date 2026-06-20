from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup


def get_profile_keyboard():
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="⭐ Избранное", callback_data="profile:favorites")],
        [InlineKeyboardButton(text="⬅️ В меню", callback_data="back:menu")]
    ])
    return keyboard