from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

def get_admin_keyboard():
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📊 Статистика", callback_data="admin:stats"), InlineKeyboardButton(text="👁 Модерация объявлений", callback_data="admin:moderation")],
        [InlineKeyboardButton(text="✅ Верификация пользователей", callback_data="admin:verify"), InlineKeyboardButton(text="💰 Подтверждение оплат", callback_data="admin:payments")],
        [InlineKeyboardButton(text="📢 Рассылка", callback_data="admin:broadcast")]
    ])
    return keyboard