from aiogram.utils.keyboard import InlineKeyboardBuilder


def main_menu_kb(role: str | None = None, show_register: bool = True):
    b = InlineKeyboardBuilder()
    # Role invites
    b.button(text="🛒 Я покупатель", callback_data="role:buyer")
    b.button(text="🛍 Я продавец", callback_data="role:seller")
    # Actions
    if show_register:
        b.button(text="📝 Регистрация", callback_data="reg:start")
    b.button(text="🧾 Профиль", callback_data="profile:view")
    b.button(text="👥 Пригласить", callback_data="invite:menu")
    b.button(text="🛒 Товары", callback_data="browse:start")
    b.button(text="🛍 Разместить товар", callback_data="sell:start")
    b.button(text="📦 Мои объявления", callback_data="seller:my")
    b.adjust(2)
    return b.as_markup()
