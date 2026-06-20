import logging
from typing import Dict, List, Optional
from aiogram import Bot
from aiogram.types import Message

logger = logging.getLogger(__name__)

# In-memory trackers (per-process)
LAST_BOT_MSG: Dict[int, int] = {}
SENT_LOG: Dict[int, List[int]] = {}

async def send_clean(bot: Bot, chat_id: int, text: str, reply_markup=None) -> Message:
    last_id = LAST_BOT_MSG.get(chat_id)
    if last_id:
        try:
            await bot.delete_message(chat_id, last_id)
        except Exception as e:
            logger.debug(f"Could not delete previous bot message {last_id} in chat {chat_id}: {e}")
    m = await bot.send_message(chat_id, text, reply_markup=reply_markup)
    LAST_BOT_MSG[chat_id] = m.message_id
    return m

def track_sent(chat_id: int, message_id: int) -> None:
    arr = SENT_LOG.get(chat_id)
    if arr is None:
        arr = []
        SENT_LOG[chat_id] = arr
    arr.append(message_id)

async def delete_chat_history(bot: Bot, chat_id: int) -> int:
    """Delete messages that bot sent to this chat during relay. Returns count deleted."""
    ids = SENT_LOG.get(chat_id) or []
    deleted = 0
    for mid in ids:
        try:
            await bot.delete_message(chat_id, mid)
            deleted += 1
        except Exception as e:
            logger.debug(f"Could not delete message {mid} in chat {chat_id}: {e}")
    SENT_LOG[chat_id] = []
    return deleted

async def delete_user_message_silent(message: Message) -> None:
    try:
        await message.delete()
    except Exception as e:
        logger.debug(f"Could not delete user message {message.message_id}: {e}")
