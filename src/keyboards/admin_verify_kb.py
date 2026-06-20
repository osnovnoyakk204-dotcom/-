from aiogram.utils.keyboard import InlineKeyboardBuilder


def verify_user_kb(tg_id: int, offset: int = 0):
    b = InlineKeyboardBuilder()
    b.button(text="✅ Подтвердить", callback_data=f"admin:verify:approve:{tg_id}:{offset}")
    b.button(text="⛔ Отклонить", callback_data=f"admin:verify:decline:{tg_id}:{offset}")
    b.button(text="➡️ Далее", callback_data=f"admin:verify:next:{offset}")
    b.adjust(2)
    return b.as_markup()


def verify_nav_kb(offset: int):
    b = InlineKeyboardBuilder()
    if offset > 0:
        b.button(text="⬅️ Назад", callback_data=f"admin:verify:prev:{offset}")
    b.button(text="➡️ Далее", callback_data=f"admin:verify:next:{offset}")
    return b.as_markup()
