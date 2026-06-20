from aiogram.types import CallbackQuery
from aiogram.exceptions import TelegramBadRequest


async def safe_answer(callback: CallbackQuery, text: str | None = None, **kwargs) -> None:
    """Answer a callback query, silently ignoring expired/old query errors."""
    try:
        await callback.answer(text, **kwargs)
    except TelegramBadRequest as e:
        if "query is too old" not in str(e) and "query ID is invalid" not in str(e):
            raise