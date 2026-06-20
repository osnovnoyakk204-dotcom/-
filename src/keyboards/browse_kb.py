from aiogram.utils.keyboard import InlineKeyboardBuilder


def browse_nav_kb(offset: int):
    b = InlineKeyboardBuilder()
    if offset > 0:
        b.button(text="⬅️ Назад", callback_data=f"browse:prev:{offset}")
    b.button(text="➡️ Далее", callback_data=f"browse:next:{offset}")
    return b.as_markup()
