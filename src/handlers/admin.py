import logging
from aiogram import Router, types, Bot
from aiogram.filters import Command
from aiogram import F
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from typing import Optional
from src.middlewares.acl import ACLMiddleware
from src.services.db_instance import db
from src.config import ADMIN_IDS

logger = logging.getLogger(__name__)
from src.keyboards.admin_kb import get_admin_keyboard
from src.keyboards.admin_verify_kb import verify_user_kb
from src.keyboards.admin_moderation_kb import listing_moderation_kb
from src.utils.helpers import safe_answer
from src.keyboards.admin_payments_kb import payment_moderation_kb
from src.utils.clean import send_clean, delete_user_message_silent

# Initialize the router
router = Router()

# Apply ACL: only admins/moderators/payment_admin can access admin router
router.message.outer_middleware(ACLMiddleware(allowed_roles={"admin", "moderator", "payment_admin"}))
router.callback_query.outer_middleware(ACLMiddleware(allowed_roles={"admin", "moderator", "payment_admin"}))

async def moderate_item(item_id: int):
    # Logic for moderating an item
    pass

async def manage_user(user_id: int):
    # Logic for managing a user
    pass

@router.message(Command("admin"))
async def admin_panel(message: types.Message, state: FSMContext):
    # Всегда показываем админ-панель с клавиатурой для допущенных ролей/ID
    try:
        await state.clear()
    except Exception as e:
        logger.warning(f"Failed to clear state in admin panel: {e}")
    await send_clean(message.bot, message.chat.id, "Админ-панель", reply_markup=get_admin_keyboard())
    await delete_user_message_silent(message)

@router.message(Command("moderate"))
async def moderate_command(message: types.Message):
    # Logic to handle moderation command
    await message.answer("Please provide the item ID to moderate.")

@router.message(Command("manage"))
async def manage_command(message: types.Message):
    # Logic to handle user management command
    await message.answer("Please provide the user ID to manage.")

class BroadcastStates(StatesGroup):
    waiting_text = State()
    confirm = State()

@router.callback_query(F.data == "admin:broadcast")
async def admin_broadcast_start(callback: types.CallbackQuery, state: FSMContext):
    await state.clear()
    await state.set_state(BroadcastStates.waiting_text)
    await callback.message.answer("✍️ Введите текст рассылки.\nОтправьте /cancel для отмены.")
    await safe_answer(callback)

@router.message(Command("cancel"))
async def admin_broadcast_cancel(message: types.Message, state: FSMContext):
    await state.clear()
    await message.answer("Отменено.")

@router.message(BroadcastStates.waiting_text)
async def admin_broadcast_receive_text(message: types.Message, state: FSMContext):
    await state.update_data(text=message.text)
    await state.set_state(BroadcastStates.confirm)
    kb = types.InlineKeyboardMarkup(inline_keyboard=[
        [types.InlineKeyboardButton(text="✅ Подтвердить", callback_data="admin:broadcast:confirm"),
         types.InlineKeyboardButton(text="❌ Отмена", callback_data="admin:broadcast:cancel")]
    ])
    await message.answer("Предпросмотр сообщения:\n\n" + message.text, reply_markup=kb)

@router.callback_query(F.data == "admin:broadcast:cancel")
async def admin_broadcast_cancel_cb(callback: types.CallbackQuery, state: FSMContext):
    await state.clear()
    await callback.message.edit_text("Рассылка отменена.")
    await safe_answer(callback)

@router.callback_query(F.data == "admin:broadcast:confirm")
async def admin_broadcast_confirm(callback: types.CallbackQuery, state: FSMContext):
    data = await state.get_data()
    text = data.get("text")
    if not text:
        await callback.message.edit_text("Нет текста для рассылки.")
        await safe_answer(callback)
        return
    await callback.message.edit_text("📤 Запускаю рассылку...")
    try:
        rows = await db.fetch("SELECT tg_id FROM users")
    except Exception:
        await callback.message.answer("БД недоступна. Попробуйте позже.")
        await safe_answer(callback)
        return
    sent = 0
    failed = 0
    import asyncio
    for r in rows:
        try:
            await callback.bot.send_message(r["tg_id"], text)
            sent += 1
            await asyncio.sleep(0.05)
        except Exception as e:
            logger.warning(f"Broadcast send failed for tg_id={r['tg_id']}: {e}")
            failed += 1
            await asyncio.sleep(0.01)
    await state.clear()
    await callback.message.answer(f"✅ Рассылка завершена. Успешно: {sent}, ошибок: {failed}.")
    await safe_answer(callback)


@router.callback_query(F.data == "admin:stats")
async def admin_stats(callback: types.CallbackQuery):
    try:
        users_total = await db.fetchval("SELECT COUNT(*) FROM users")
        users_verified = await db.fetchval("SELECT COUNT(*) FROM users WHERE status = 'verified'")
        users_pending = await db.fetchval("SELECT COUNT(*) FROM users WHERE status = 'pending'")

        listings_total = await db.fetchval("SELECT COUNT(*) FROM listings")
        listings_pending = await db.fetchval("SELECT COUNT(*) FROM listings WHERE status = 'pending'")
        listings_approved = await db.fetchval("SELECT COUNT(*) FROM listings WHERE status = 'approved'")
        listings_rejected = await db.fetchval("SELECT COUNT(*) FROM listings WHERE status = 'rejected'")

        payments_total = await db.fetchval("SELECT COUNT(*) FROM payments")
        payments_pending = await db.fetchval("SELECT COUNT(*) FROM payments WHERE status = 'pending'")
        payments_approved = await db.fetchval("SELECT COUNT(*) FROM payments WHERE status = 'approved'")
        payments_rejected = await db.fetchval("SELECT COUNT(*) FROM payments WHERE status = 'rejected'")
        payments_sum_approved = await db.fetchval("SELECT COALESCE(SUM(amount),0) FROM payments WHERE status = 'approved'")

        # За сегодня
        users_today = await db.fetchval("SELECT COUNT(*) FROM users WHERE created_at::date = CURRENT_DATE")
        listings_today = await db.fetchval("SELECT COUNT(*) FROM listings WHERE created_at::date = CURRENT_DATE")
        payments_today = await db.fetchval("SELECT COUNT(*) FROM payments WHERE created_at::date = CURRENT_DATE")
        payments_sum_today = await db.fetchval("SELECT COALESCE(SUM(amount),0) FROM payments WHERE status = 'approved' AND created_at::date = CURRENT_DATE")
    except Exception:
        await callback.message.answer("БД недоступна. Попробуйте позже.")
        await safe_answer(callback)
        return

    text = (
        "📊 Статистика\n\n"
        "👥 Пользователи\n"
        f"Всего: {users_total}\n"
        f"Верифицированы: {users_verified} | На проверке: {users_pending}\n\n"
        "📦 Объявления\n"
        f"Всего: {listings_total}\n"
        f"Одобрены: {listings_approved} | На модерации: {listings_pending} | Отклонены: {listings_rejected}\n\n"
        "💳 Платежи\n"
        f"Всего: {payments_total}\n"
        f"Одобрены: {payments_approved} | В ожидании: {payments_pending} | Отклонены: {payments_rejected}\n"
        f"Сумма подтверждённых: {payments_sum_approved} ₽\n\n"
        "🗓 За сегодня\n"
        f"Новые пользователи: {users_today}\n"
        f"Новые объявления: {listings_today}\n"
        f"Новые оплаты: {payments_today}\n"
        f"Сумма подтверждённых оплат: {payments_sum_today} ₽"
    )
    await callback.message.answer(text)
    await safe_answer(callback)


async def _render_pending_user(bot: Bot, chat_id: int, offset: int = 0):
    try:
        rows = await db.list_users_by_status("pending", limit=1, offset=offset)
    except Exception:
        await bot.send_message(chat_id, "БД недоступна. Попробуйте позже.")
        return
    if not rows:
        await bot.send_message(chat_id, "Нет пользователей на проверке.")
        return
    row = rows[0]
    text = (
        "👤 Пользователь на верификации\n"
        f"TG ID: {row['tg_id']}\n"
        f"Username: @{row['username'] or '-'}\n"
        f"Имя: {row['full_name'] or '-'}\n"
        f"Город: {row['city'] or '-'}\n"
        f"Телефон: {row['phone_number'] or '-'}\n"
        f"Статус: {row['status']}\n"
    )
    await bot.send_message(chat_id, text, reply_markup=verify_user_kb(row['tg_id'], offset))


@router.callback_query(F.data == "admin:verify")
async def admin_verify_open(callback: types.CallbackQuery):
    await _render_pending_user(callback.bot, callback.message.chat.id, offset=0)
    await safe_answer(callback)


@router.callback_query(F.data.startswith("admin:verify:next:"))
async def admin_verify_next(callback: types.CallbackQuery):
    parts = callback.data.split(":")
    try:
        offset = int(parts[-1]) + 1
    except Exception:
        offset = 0
    await _render_pending_user(callback.bot, callback.message.chat.id, offset=offset)
    await safe_answer(callback)


@router.callback_query(F.data.startswith("admin:verify:prev:"))
async def admin_verify_prev(callback: types.CallbackQuery):
    parts = callback.data.split(":")
    try:
        offset = max(int(parts[-1]) - 1, 0)
    except Exception:
        offset = 0
    await _render_pending_user(callback.bot, callback.message.chat.id, offset=offset)
    await safe_answer(callback)


@router.callback_query(F.data.startswith("admin:verify:approve:"))
async def admin_verify_approve(callback: types.CallbackQuery):
    # admin:verify:approve:tg_id:offset
    parts = callback.data.split(":")
    try:
        tg_id = int(parts[-2])
        offset = int(parts[-1])
    except Exception:
        await callback.answer("Ошибка параметров", show_alert=True)
        return
    try:
        await db.set_user_status(tg_id, "verified")
    except Exception:
        await callback.answer("БД недоступна", show_alert=True)
        return
    try:
        await callback.bot.send_message(tg_id, "✅ ВЕРИФИКАЦИЯ ПРОЙДЕНА! Статус: 🟢 Верифицированный")
    except Exception as e:
        logger.warning(f"Could not notify user {tg_id} about verification approval: {e}")
    await callback.message.edit_text("Пользователь верифицирован.")
    await _render_pending_user(callback.bot, callback.message.chat.id, offset=offset)
    await callback.answer()


@router.callback_query(F.data.startswith("admin:verify:decline:"))
async def admin_verify_decline(callback: types.CallbackQuery):
    # admin:verify:decline:tg_id:offset
    parts = callback.data.split(":")
    try:
        tg_id = int(parts[-2])
        offset = int(parts[-1])
    except Exception:
        await callback.answer("Ошибка параметров", show_alert=True)
        return
    try:
        await db.set_user_status(tg_id, "unverified")
    except Exception:
        await callback.answer("БД недоступна", show_alert=True)
        return
    try:
        await callback.bot.send_message(tg_id, "⛔️ Верификация отклонена. Вы можете повторно подать заявку.")
    except Exception as e:
        logger.warning(f"Could not notify user {tg_id} about verification decline: {e}")
    await callback.message.edit_text("Заявка отклонена.")
    await _render_pending_user(callback.bot, callback.message.chat.id, offset=offset)
    await callback.answer()

@router.message(Command("verify"))
async def verify_user_cmd(message: types.Message):
    parts = message.text.strip().split()
    if len(parts) < 2 or not parts[1].isdigit():
        await message.answer("Использование: /verify <tg_id>")
        return
    tg_id = int(parts[1])
    # Try set status to verified
    try:
        await db.set_user_status(tg_id, "verified")
    except Exception:
        # If DB not available, inform admin
        await message.answer("Не удалось обновить статус в БД (возможно, БД недоступна).")
        return
    try:
        await message.bot.send_message(tg_id, "✅ ВЕРИФИКАЦИЯ ПРОЙДЕНА! Статус: 🟢 Верифицированный")
    except Exception as e:
        logger.warning(f"Could not notify user {tg_id} about verification: {e}")
        await message.answer(f"Пользователь верифицирован, но уведомление не доставлено: {e}")
    await message.answer(f"Пользователь {tg_id} верифицирован.")


# ====== MODERATION: LISTINGS ======
async def _render_pending_listing(bot: Bot, chat_id: int, offset: int = 0):
    try:
        rows = await db.list_listings_by_status("pending", limit=1, offset=offset)
    except Exception:
        await bot.send_message(chat_id, "БД недоступна. Попробуйте позже.")
        return
    if not rows:
        await bot.send_message(chat_id, "Нет объявлений на модерации.")
        return
    row = rows[0]
    text = (
        "📦 Объявление на модерации\n"
        f"ID: {row['id']}\n"
        f"Игра: {row['game']}\n"
        f"Категория: {row['category']}\n"
        f"Название: {row['title']}\n"
        f"Описание: {row['description'] or '-'}\n"
        f"Цена: {row['price']} ₽\n"
        f"Передача: {row['delivery'] or '-'}\n"
        f"Статус: {row['status']}\n"
    )
    from src.keyboards.admin_moderation_kb import listing_moderation_kb
    await bot.send_message(chat_id, text, reply_markup=listing_moderation_kb(row['id'], offset))


@router.callback_query(F.data == "admin:moderation")
async def admin_moderation_open(callback: types.CallbackQuery):
    await _render_pending_listing(callback.bot, callback.message.chat.id, offset=0)
    await safe_answer(callback)


@router.callback_query(F.data.startswith("admin:mod:next:"))
async def admin_moderation_next(callback: types.CallbackQuery):
    parts = callback.data.split(":")
    try:
        offset = int(parts[-1]) + 1
    except Exception:
        offset = 0
    await _render_pending_listing(callback.bot, callback.message.chat.id, offset=offset)
    await safe_answer(callback)


@router.callback_query(F.data.startswith("admin:mod:approve:"))
async def admin_moderation_approve(callback: types.CallbackQuery):
    # admin:mod:approve:listing_id:offset
    parts = callback.data.split(":")
    try:
        listing_id = int(parts[-2])
        offset = int(parts[-1])
    except Exception:
        await callback.answer("Ошибка параметров", show_alert=True)
        return
    try:
        await db.set_listing_status(listing_id, "approved")
    except Exception:
        await callback.answer("БД недоступна", show_alert=True)
        return
    await callback.message.edit_text("Объявление одобрено.")
    await _render_pending_listing(callback.bot, callback.message.chat.id, offset=offset)
    await callback.answer()


# ====== PAYMENTS MODERATION ======
async def _render_pending_payment(bot: Bot, chat_id: int, offset: int = 0, channel: str | None = None):
    try:
        rows = await db.list_payments_by_status("pending", limit=1, offset=offset, channel=channel)
    except Exception:
        await bot.send_message(chat_id, "БД недоступна. Попробуйте позже.")
        return
    if not rows:
        await bot.send_message(chat_id, "Нет оплат на подтверждение.")
        return
    row = rows[0]
    text = (
        "💳 Оплата на подтверждении\n"
        f"ID: {row['id']}\n"
        f"Игра: {row['game']}\n"
        f"Канал: {'@alyans_grup' if row['channel']=='alyans' else '@b_013_s'}\n"
        f"Сумма: {row['amount']} ₽\n"
        f"Статус: {row['status']}\n"
    )
    await bot.send_message(chat_id, text, reply_markup=payment_moderation_kb(row['id'], offset))


@router.callback_query(F.data == "admin:payments")
async def admin_payments_open(callback: types.CallbackQuery):
    await _render_pending_payment(callback.bot, callback.message.chat.id, offset=0)
    await safe_answer(callback)


@router.callback_query(F.data.startswith("admin:pay:next:"))
async def admin_payments_next(callback: types.CallbackQuery):
    parts = callback.data.split(":")
    try:
        offset = int(parts[-1]) + 1
    except Exception:
        offset = 0
    await _render_pending_payment(callback.bot, callback.message.chat.id, offset=offset)
    await safe_answer(callback)


@router.callback_query(F.data.startswith("admin:pay:approve:"))
async def admin_payments_approve(callback: types.CallbackQuery):
    # admin:pay:approve:payment_id:offset
    parts = callback.data.split(":")
    try:
        payment_id = int(parts[-2])
        offset = int(parts[-1])
    except Exception:
        await callback.answer("Ошибка параметров", show_alert=True)
        return
    try:
        await db.set_payment_status(payment_id, "approved")
        pay = await db.get_payment_by_id(payment_id)
        if pay and pay.get('listing_id') and pay.get('seller_tg_id'):
            await db.grant_contact(buyer_tg_id=pay['tg_id'], seller_tg_id=pay['seller_tg_id'], listing_id=pay['listing_id'])
        # If it's a promotion payment (amount == 30), activate paid promotion
        if pay and float(pay.get('amount') or 0) == 30.0 and pay.get('listing_id'):
            try:
                await db.promote_listing_paid(pay['listing_id'], hours=24)
            except Exception as e:
                logger.error(f"Failed to activate paid promotion for listing {pay['listing_id']}: {e}")
    except Exception:
        await callback.answer("БД недоступна", show_alert=True)
        return
    await callback.message.edit_text("Оплата подтверждена.")
    await _render_pending_payment(callback.bot, callback.message.chat.id, offset=offset)
    await safe_answer(callback)


@router.callback_query(F.data.startswith("admin:pay:decline:"))
async def admin_payments_decline(callback: types.CallbackQuery):
    # admin:pay:decline:payment_id:offset
    parts = callback.data.split(":")
    try:
        payment_id = int(parts[-2])
        offset = int(parts[-1])
    except Exception:
        await callback.answer("Ошибка параметров", show_alert=True)
        return
    try:
        await db.set_payment_status(payment_id, "rejected")
    except Exception:
        await callback.answer("БД недоступна", show_alert=True)
        return
    await callback.message.edit_text("Оплата отклонена.")
    await _render_pending_payment(callback.bot, callback.message.chat.id, offset=offset)
    await safe_answer(callback)


@router.callback_query(F.data.startswith("admin:mod:decline:"))
async def admin_moderation_decline(callback: types.CallbackQuery):
    # admin:mod:decline:listing_id:offset
    parts = callback.data.split(":")
    try:
        listing_id = int(parts[-2])
        offset = int(parts[-1])
    except Exception:
        await callback.answer("Ошибка параметров", show_alert=True)
        return
    try:
        await db.set_listing_status(listing_id, "rejected")
    except Exception:
        await callback.answer("БД недоступна", show_alert=True)
        return
    await callback.message.edit_text("Объявление отклонено.")
    await _render_pending_listing(callback.bot, callback.message.chat.id, offset=offset)
    await callback.answer()