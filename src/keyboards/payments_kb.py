from aiogram.utils.keyboard import InlineKeyboardBuilder
from src.constants.games import SUPPORTED_GAMES


def payment_games_kb():
    b = InlineKeyboardBuilder()
    for g in SUPPORTED_GAMES:
        b.button(text=g, callback_data=f"pay:game:{g}")
    b.button(text="❌ Отмена", callback_data="pay:cancel")
    b.adjust(2)
    return b.as_markup()


def proof_skip_kb():
    b = InlineKeyboardBuilder()
    b.button(text="Пропустить", callback_data="pay:skip_proof")
    b.button(text="❌ Отмена", callback_data="pay:cancel")
    b.adjust(2)
    return b.as_markup()
