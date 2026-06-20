from aiogram.utils.keyboard import InlineKeyboardBuilder


def payment_moderation_kb(payment_id: int, offset: int = 0):
    b = InlineKeyboardBuilder()
    b.button(text="✅ Подтвердить оплату", callback_data=f"admin:pay:approve:{payment_id}:{offset}")
    b.button(text="⛔ Отклонить", callback_data=f"admin:pay:decline:{payment_id}:{offset}")
    b.button(text="➡️ Далее", callback_data=f"admin:pay:next:{offset}")
    b.adjust(2)
    return b.as_markup()
