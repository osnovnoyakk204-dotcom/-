import logging
from aiogram import Router, types, F
import re
from aiogram.utils.keyboard import InlineKeyboardBuilder
from src.services.db_instance import db
from src.utils.clean import track_sent, delete_chat_history

logger = logging.getLogger(__name__)

router = Router()


def end_chat_kb():
    b = InlineKeyboardBuilder()
    b.button(text="⛔ Завершить чат", callback_data="chat:end")
    return b.as_markup()

def after_end_kb(other_id: int):
    b = InlineKeyboardBuilder()
    b.button(text="🗑 Удалить диалог", callback_data=f"chat:delete:{other_id}")
    return b.as_markup()


@router.callback_query(F.data.startswith("act:chat:"))
async def start_chat(callback: types.CallbackQuery):
    # act:chat:listing_id:seller_tg_id
    parts = callback.data.split(":")
    try:
        listing_id = int(parts[2])
        seller_tg_id = int(parts[3])
        buyer_tg_id = callback.from_user.id
    except Exception:
        await callback.answer("Ошибка параметров", show_alert=True)
        return
    # Check existing active session for buyer
    try:
        existing = await db.get_active_session_by_user(buyer_tg_id)
    except Exception as e:
        logger.error(f"Failed to check existing chat session for user {buyer_tg_id}: {e}")
        existing = None
    if existing and (existing["buyer_tg_id"] == buyer_tg_id and existing["seller_tg_id"] == seller_tg_id):
        await callback.message.edit_text("Анонимный чат уже активен.", reply_markup=end_chat_kb())
        try:
            await callback.answer()
        except Exception:
            pass
        return
    # Create new session
    try:
        session_id = await db.create_chat_session(buyer_tg_id=buyer_tg_id, seller_tg_id=seller_tg_id, listing_id=listing_id)
    except Exception:
        await callback.message.edit_text("Не удалось создать чат (БД недоступна). Попробуйте позже.")
        return
    # Notify both sides
    await callback.message.edit_text("Анонимный чат создан. Пишите сюда — сообщение будет отправлено продавцу.", reply_markup=end_chat_kb())
    try:
        await callback.bot.send_message(seller_tg_id, "Покупатель открыл анонимный чат по вашему объявлению. Отвечайте здесь — сообщения будут доставляться покупателю.", reply_markup=end_chat_kb())
    except Exception as e:
        logger.warning(f"Could not notify seller {seller_tg_id} about new chat: {e}")
    try:
        await callback.answer()
    except Exception:
        pass


@router.callback_query(F.data == "chat:end")
async def end_chat_cb(callback: types.CallbackQuery):
    try:
        sess = await db.get_active_session_by_user(callback.from_user.id)
        if not sess:
            await callback.answer("Активных чатов нет", show_alert=True)
            return
        await db.close_chat_session(sess["id"])
    except Exception:
        await callback.answer("Ошибка закрытия чата", show_alert=True)
        return
    other_id = sess["seller_tg_id"] if sess["buyer_tg_id"] == callback.from_user.id else sess["buyer_tg_id"]
    await callback.message.edit_text("Чат завершён.", reply_markup=after_end_kb(other_id))
    try:
        await callback.bot.send_message(other_id, "Собеседник завершил чат.")
    except Exception as e:
        logger.warning(f"Could not notify other party {other_id} about chat end: {e}")
    try:
        await callback.answer()
    except Exception:
        pass


@router.callback_query(F.data.startswith("chat:delete:"))
async def delete_chat_history_cb(callback: types.CallbackQuery):
    parts = callback.data.split(":")
    try:
        other_id = int(parts[2])
    except Exception:
        other_id = None
    deleted = await delete_chat_history(callback.bot, callback.message.chat.id)
    try:
        await callback.message.edit_text(f"Диалог удалён. Удалено сообщений: {deleted}.")
    except Exception:
        pass
    # Попросим собеседника также удалить у себя
    if other_id:
        try:
            await callback.bot.send_message(other_id, "Партнёр удалил диалог. Нажмите для очистки у себя.", reply_markup=after_end_kb(callback.message.chat.id))
        except Exception as e:
            logger.warning(f"Could not notify other party {other_id} about chat deletion: {e}")
    try:
        await callback.answer()
    except Exception:
        pass


@router.message()
async def relay_messages(message: types.Message):
    # Ignore commands
    if message.text and message.text.startswith("/"):
        return
    # Relay only when session active
    try:
        sess = await db.get_active_session_by_user(message.from_user.id)
    except Exception as e:
        logger.error(f"Failed to lookup active chat session for user {message.from_user.id}: {e}")
        sess = None
    if not sess:
        return
    target_id = sess["seller_tg_id"] if sess["buyer_tg_id"] == message.from_user.id else sess["buyer_tg_id"]
    try:
        if message.text:
            text = message.text
            # Anti-spam: hide usernames and links
            text = re.sub(r"@\w+", "[скрыто]", text)
            text = re.sub(r"https?://\S+", "[ссылка скрыта]", text)
            m = await message.bot.send_message(target_id, text)
            track_sent(target_id, m.message_id)
        elif message.photo:
            m = await message.bot.send_photo(target_id, message.photo[-1].file_id, caption=message.caption or None)
            track_sent(target_id, m.message_id)
        elif message.document:
            m = await message.bot.send_document(target_id, message.document.file_id, caption=message.caption or None)
            track_sent(target_id, m.message_id)
        elif message.sticker:
            m = await message.bot.send_sticker(target_id, message.sticker.file_id)
            track_sent(target_id, m.message_id)
        else:
            m = await message.bot.send_message(target_id, "[Неподдерживаемый тип сообщения]")
            track_sent(target_id, m.message_id)
    except Exception as e:
        logger.error(f"Failed to relay message from {message.from_user.id} to {target_id}: {e}")
        try:
            await message.answer("Не удалось доставить сообщение собеседнику. Попробуйте ещё раз.")
        except Exception:
            pass


@router.callback_query(F.data.startswith("act:contacts:"))
async def show_contacts(callback: types.CallbackQuery):
    parts = callback.data.split(":")
    try:
        listing_id = int(parts[2])
        seller_tg_id = int(parts[3])
        buyer_tg_id = callback.from_user.id
    except Exception:
        await callback.answer("Ошибка параметров", show_alert=True)
        return
    try:
        has = await db.has_contact_grant(buyer_tg_id, seller_tg_id, listing_id)
    except Exception as e:
        logger.error(f"Failed to check contact grant for buyer {buyer_tg_id}, seller {seller_tg_id}: {e}")
        has = False
    if not has:
        await callback.answer("Контакты доступны после подтверждённой оплаты. Нажмите 'Купить сейчас'.", show_alert=True)
        return
    # Fetch seller contacts
    try:
        seller = await db.fetchrow("SELECT username, phone_number FROM users WHERE tg_id = $1", seller_tg_id)
    except Exception as e:
        logger.error(f"Failed to fetch seller contacts for tg_id={seller_tg_id}: {e}")
        seller = None
    if not seller:
        await callback.message.answer("Контакты временно недоступны.")
    else:
        text = "Контакты продавца:\n" + \
               (f"Username: @{seller['username']}\n" if seller.get('username') else "") + \
               (f"Телефон: {seller['phone_number']}\n" if seller.get('phone_number') else "")
        if not text.strip():
            text = "Контакты продавца не заполнены. Напишите в чат."
        await callback.message.answer(text)
    try:
        await callback.answer()
    except Exception:
        pass
