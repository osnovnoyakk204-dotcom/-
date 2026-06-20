from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

def get_items_keyboard():
    keyboard = InlineKeyboardMarkup(row_width=2)
    keyboard.add(
        InlineKeyboardButton("View Items", callback_data="view_items"),
        InlineKeyboardButton("Sell Item", callback_data="sell_item"),
        InlineKeyboardButton("My Items", callback_data="my_items"),
        InlineKeyboardButton("Back", callback_data="back")
    )
    return keyboard