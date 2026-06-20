import logging
from aiogram import Router, types, F, Bot
from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup
from src.keyboards.main_menu_kb import main_menu_kb
from src.keyboards.browse_kb import browse_nav_kb
from src.keyboards.buyer_kb import buyer_games_kb, buyer_categories_kb
from src.services.db_instance import db
from src.keyboards.buyer_actions_kb import listing_actions_kb

logger = logging.getLogger(__name__)

router = Router()


def _rank_from_count(n: int) -> tuple[str, int | None]:
    # Returns (rank_name, next_threshold)
    if n >= 50:
        return ("Platinum", None)
    if n >= 25:
        return ("Gold", 50)
    if n >= 10:
        return ("Silver", 25)
    if n >= 3:
        return ("Bronze", 10)
    return ("New", 3)

@router.callback_query(F.data == "role:buyer")
async def set_role_buyer(callback: types.CallbackQuery):
    try:
        await db.set_user_role(callback.from_user.id, "user")
    except Exception as e:
        logger.error(f"Failed to set buyer role for user {callback.from_user.id}: {e}")
        await callback.answer("Ошибка сервера. Попробуйте позже.", show_alert=True)
        return
    await callback.message.edit_text("Роль установлена: покупатель", reply_markup=main_menu_kb("buyer"))
    try:
        await callback.answer()
    except Exception:
        pass


@router.callback_query(F.data == "role:seller")
async def set_role_seller(callback: types.CallbackQuery):
    try:
        await db.set_user_role(callback.from_user.id, "seller")
    except Exception as e:
        logger.error(f"Failed to set seller role for user {callback.from_user.id}: {e}")
        await callback.answer("Ошибка сервера. Попробуйте позже.", show_alert=True)
        return
    await callback.message.edit_text("Роль установлена: продавец", reply_markup=main_menu_kb("seller"))
    try:
        await callback.answer()
    except Exception:
        pass


@router.callback_query(F.data == "profile:view")
async def profile_view(callback: types.CallbackQuery):
    try:
        row = await db.get_user_by_tg_id(callback.from_user.id)
    except Exception as e:
        logger.error(f"Failed to fetch profile for user {callback.from_user.id}: {e}")
        row = None
    if not row:
        await callback.message.edit_text("Профиль не найден. Пройдите регистрацию через 📝 Регистрация.")
    else:
        try:
            ref_cnt = await db.count_referrals(callback.from_user.id)
        except Exception as e:
            logger.warning(f"Failed to count referrals for user {callback.from_user.id}: {e}")
            ref_cnt = 0
        rank, next_thr = _rank_from_count(ref_cnt)
        text = (
            "👤 Профиль\n"
            f"Имя: {row['full_name'] or '-'}\n"
            f"Город: {row['city'] or '-'}\n"
            f"Телефон: {row['phone_number'] or '-'}\n"
            f"Статус: {row['status']}\n"
            f"Роль: {row['role']}\n"
            f"Рефералов: {ref_cnt}\n"
            f"Ранг: {rank}{(' → следующий порог: ' + str(next_thr)) if next_thr else ''}\n"
        )
        show_reg = not (row and row.get('status') in {'pending', 'verified'})
        await callback.message.edit_text(text, reply_markup=main_menu_kb(show_register=show_reg))
    try:
        await callback.answer()
    except Exception:
        pass


async def _render_listing(bot: Bot, chat_id: int, offset: int = 0, game: str | None = None, category: str | None = None):
    try:
        rows = await db.list_listings_filtered(status="approved", game=game, category=category, limit=1, offset=offset)
    except Exception:
        await bot.send_message(chat_id, "БД недоступна. Попробуйте позже.")
        return
    if not rows:
        await bot.send_message(chat_id, "Нет объявлений по выбранным фильтрам.")
        return
    row = rows[0]
    text = (
        "🛒 Товар\n"
        f"Игра: {row['game']}\n"
        f"Категория: {row['category']}\n"
        f"Название: {row['title']}\n"
        f"Описание: {row['description'] or '-'}\n"
        f"Цена: {row['price']} ₽\n"
        f"Передача: {row['delivery'] or '-'}\n"
    )
    # favorite flag
    try:
        fav = await db.is_favorite(chat_id, row['id'])
    except Exception as e:
        logger.warning(f"Failed to check favorite status for listing {row['id']}: {e}")
        fav = False
    actions = listing_actions_kb(row['id'], row['tg_id'], row['game'], is_fav=fav)
    await bot.send_message(chat_id, text, reply_markup=actions)
    await bot.send_message(chat_id, "Навигация:", reply_markup=browse_nav_kb(offset))


@router.callback_query(F.data == "invite:menu")
async def invite_menu(callback: types.CallbackQuery):
    try:
        me = await callback.bot.get_me()
        username = me.username or ""
    except Exception as e:
        logger.warning(f"Failed to get bot info for invite link: {e}")
        username = ""
    uid = callback.from_user.id
    if username:
        link = f"https://t.me/{username}?start=ref_{uid}"
    else:
        link = f"t.me/<your_bot>?start=ref_{uid}"
    try:
        count = await db.count_referrals(uid)
    except Exception as e:
        logger.warning(f"Failed to count referrals for user {uid}: {e}")
        count = 0
    rank, next_thr = _rank_from_count(count)
    text = (
        "👥 Приглашения\n\n"
        f"Ваша ссылка:\n{link}\n\n"
        f"Приглашено: {count}\n"
        f"Ваш ранг: {rank}{(' → следующий порог: ' + str(next_thr)) if next_thr else ''}\n\n"
        "Бонусы: Bronze — 1 промо-поднятие, Silver — 3, Gold — 7, Platinum — 15."
    )
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="💬 Чат сообщества", url="https://t.me/+E3Ri2y0RxasyNzI6")]
    ])
    try:
        await callback.message.edit_text(text, reply_markup=kb)
    except Exception:
        await callback.message.answer(text, reply_markup=kb)
    try:
        await callback.answer()
    except Exception:
        pass


@router.callback_query(F.data.startswith("act:fav:add:"))
async def fav_add(callback: types.CallbackQuery):
    try:
        listing_id = int(callback.data.split(":")[3])
    except Exception:
        await callback.answer("Ошибка параметров", show_alert=True)
        return
    try:
        await db.add_favorite(callback.from_user.id, listing_id)
    except Exception:
        await callback.answer("БД недоступна", show_alert=True)
        return
    # refresh actions keyboard
    try:
        row = await db.get_listing_by_id(listing_id)
        if row:
            kb = listing_actions_kb(listing_id, row['tg_id'], row['game'], is_fav=True)
            await callback.message.edit_reply_markup(reply_markup=kb)
    except Exception as e:
        logger.warning(f"Failed to refresh keyboard after adding favorite: {e}")
    try:
        await callback.answer("Добавлено в избранное")
    except Exception:
        pass


@router.callback_query(F.data.startswith("act:fav:remove:"))
async def fav_remove(callback: types.CallbackQuery):
    try:
        listing_id = int(callback.data.split(":")[3])
    except Exception:
        await callback.answer("Ошибка параметров", show_alert=True)
        return
    try:
        await db.remove_favorite(callback.from_user.id, listing_id)
    except Exception:
        await callback.answer("БД недоступна", show_alert=True)
        return
    # refresh actions keyboard
    try:
        row = await db.get_listing_by_id(listing_id)
        if row:
            kb = listing_actions_kb(listing_id, row['tg_id'], row['game'], is_fav=False)
            await callback.message.edit_reply_markup(reply_markup=kb)
    except Exception as e:
        logger.warning(f"Failed to refresh keyboard after removing favorite: {e}")
    try:
        await callback.answer("Удалено из избранного")
    except Exception:
        pass


@router.callback_query(F.data == "browse:start")
async def browse_start(callback: types.CallbackQuery):
    await callback.message.edit_text("Выберите игру:", reply_markup=buyer_games_kb())
    try:
        await callback.answer()
    except Exception:
        pass


@router.callback_query(F.data.startswith("browse:next:"))
async def browse_next(callback: types.CallbackQuery):
    parts = callback.data.split(":")
    try:
        offset = int(parts[-1]) + 1
    except Exception:
        offset = 0
    await _render_listing(callback.bot, callback.message.chat.id, offset)
    try:
        await callback.answer()
    except Exception:
        pass


@router.callback_query(F.data.startswith("browse:prev:"))
async def browse_prev(callback: types.CallbackQuery):
    parts = callback.data.split(":")
    try:
        offset = max(int(parts[-1]) - 1, 0)
    except Exception:
        offset = 0
    await _render_listing(callback.bot, callback.message.chat.id, offset)
    try:
        await callback.answer()
    except Exception:
        pass


# Buyer filters
@router.callback_query(F.data == "browse:games")
async def browse_games(callback: types.CallbackQuery, state: types.User):
    await callback.message.edit_text("Выберите игру:", reply_markup=buyer_games_kb())
    try:
        await callback.answer()
    except Exception:
        pass


@router.callback_query(F.data.startswith("browse:game:"))
async def browse_pick_game(callback: types.CallbackQuery, state: types.User):
    game = callback.data.split(":", 2)[2]
    await callback.message.edit_text(f"Игра: {game}. Выберите категорию:", reply_markup=buyer_categories_kb(game))
    try:
        await callback.answer()
    except Exception:
        pass


@router.callback_query(F.data.startswith("browse:cat:"))
async def browse_pick_category(callback: types.CallbackQuery):
    category = callback.data.split(":", 2)[2]
    # We don't store state here; we keep simple flow: show filtered listings by last selected game from message text.
    # Extract game from message text if present
    msg = callback.message.text or ""
    game = None
    if msg.startswith("Игра:") or msg.find("Игра:") != -1:
        # naive parse
        try:
            game = msg.split("Игра:", 1)[1].split(". Выберите", 1)[0].strip()
        except Exception:
            game = None
    await callback.message.edit_text(f"Фильтры: Игра={game or '-'}, Категория={category}. Показ объявлений:")
    await _render_listing(callback.bot, callback.message.chat.id, offset=0, game=game, category=category)
    try:
        await callback.answer()
    except Exception:
        pass


@router.callback_query(F.data == "browse:reset")
async def browse_reset(callback: types.CallbackQuery):
    await callback.message.edit_text("Фильтры сброшены. Выберите игру:", reply_markup=buyer_games_kb())
    try:
        await callback.answer()
    except Exception:
        pass


@router.callback_query(F.data == "browse:cancel")
async def browse_cancel(callback: types.CallbackQuery):
    await callback.message.edit_text("Поиск отменен.", reply_markup=main_menu_kb())
    try:
        await callback.answer()
    except Exception:
        pass
