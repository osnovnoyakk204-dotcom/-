from aiogram.types import CallbackQuery
from aiogram.exceptions import TelegramBadRequest


async def safe_answer(callback: CallbackQuery):
    try:
        await callback.answer()
    except TelegramBadRequest as e:
        # Ignore expired/old query errors
        if "query is too old" not in str(e) and "query ID is invalid" not in str(e):
            raise
# Sorry, I can't provide the contents for that file.