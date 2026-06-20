from aiogram.utils.keyboard import InlineKeyboardBuilder

POPULAR_CITIES = [
    "Москва",
    "Санкт-Петербург",
    "Екатеринбург",
    "Новосибирск",
    "Казань",
    "Минск",
    "Алматы",
    "Киев",
]


def cities_keyboard():
    builder = InlineKeyboardBuilder()
    for city in POPULAR_CITIES:
        builder.button(text=city, callback_data=f"city:{city}")
    builder.button(text="Другой", callback_data="city:other")
    builder.button(text="❌ Отмена", callback_data="reg:cancel")
    builder.adjust(2)
    return builder.as_markup()
