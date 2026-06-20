from aiogram.types import Message
from aiogram.exceptions import TelegramBadRequest


async def safe_edit_text(message: Message, text: str, **kwargs) -> None:
    """Edit message text, silently ignoring 'message is not modified' errors."""
    try:
        await message.edit_text(text, **kwargs)
    except TelegramBadRequest as e:
        if "message is not modified" not in str(e):
            raise
