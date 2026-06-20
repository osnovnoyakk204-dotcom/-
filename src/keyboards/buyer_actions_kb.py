from aiogram.utils.keyboard import InlineKeyboardBuilder


def listing_actions_kb(listing_id: int, seller_tg_id: int, game: str, is_fav: bool = False):
    b = InlineKeyboardBuilder()
    b.button(text="💬 Анонимный чат", callback_data=f"act:chat:{listing_id}:{seller_tg_id}")
    b.button(text="📞 Показать контакты", callback_data=f"act:contacts:{listing_id}:{seller_tg_id}")
    # Favorite toggle
    if is_fav:
        b.button(text="🗑 Удалить из избранного", callback_data=f"act:fav:remove:{listing_id}")
    else:
        b.button(text="⭐ В избранное", callback_data=f"act:fav:add:{listing_id}")
    b.button(text="🛒 Купить сейчас", callback_data=f"pay:start:{listing_id}:{seller_tg_id}:{game}")
    b.adjust(1)
    return b.as_markup()
