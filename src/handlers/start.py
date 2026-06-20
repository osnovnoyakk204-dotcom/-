import logging
from aiogram import Router, types
from aiogram.filters import Command
from src.keyboards.main_menu_kb import main_menu_kb
from src.services.db_instance import db
from src.utils.clean import send_clean, delete_user_message_silent

logger = logging.getLogger(__name__)

router = Router()


WELCOME_TEXT = (
    "GAMEVERSE 🎮\n"
    "Твой игровой рынок в телеграме!\n\n"
    "Выбери роль и действие."
)


@router.message(Command("start", "menu"))
async def start_command_handler(message: types.Message):
    # Handle deep-link referrals: /start ref_<tg_id>
    try:
        parts = (message.text or "").split()
        if parts and parts[0].startswith("/start") and len(parts) > 1 and parts[1].startswith("ref_"):
            referrer = int(parts[1].split("ref_", 1)[1])
            await db.add_referral_if_absent(referrer, message.from_user.id)
    except Exception as e:
        logger.error(f"Failed to process referral for user {message.from_user.id}: {e}")
    show_reg = True
    try:
        row = await db.get_user_by_tg_id(message.from_user.id)
        if row and row.get("status") in {"pending", "verified"}:
            show_reg = False
    except Exception as e:
        logger.warning(f"Failed to fetch user status for {message.from_user.id}: {e}")
    await send_clean(message.bot, message.chat.id, WELCOME_TEXT, reply_markup=main_menu_kb(show_register=show_reg))
    await delete_user_message_silent(message)