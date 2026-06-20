from aiogram.utils.keyboard import InlineKeyboardBuilder


def listing_moderation_kb(listing_id: int, offset: int = 0):
    b = InlineKeyboardBuilder()
    b.button(text="✅ Одобрить", callback_data=f"admin:mod:approve:{listing_id}:{offset}")
    b.button(text="⛔ Отклонить", callback_data=f"admin:mod:decline:{listing_id}:{offset}")
    b.button(text="➡️ Далее", callback_data=f"admin:mod:next:{offset}")
    b.adjust(2)
    return b.as_markup()
