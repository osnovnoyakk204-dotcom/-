import logging
from aiogram import Router, types, F
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import StatesGroup, State

from src.keyboards.seller_kb import sell_games_kb, matreshka_categories_kb, confirm_listing_kb
from src.constants.games import SUPPORTED_GAMES
from src.constants.games import MATRESHKA_CATEGORIES
from src.services.db_instance import db
from aiogram.utils.keyboard import InlineKeyboardBuilder
from datetime import datetime

logger = logging.getLogger(__name__)

router = Router()


class SellStates(StatesGroup):
    game = State()
    category = State()
    title = State()
    description = State()
    price = State()
    delivery = State()


@router.callback_query(F.data == "sell:start")
async def sell_start_cb(callback: types.CallbackQuery, state: FSMContext):
    await state.clear()
    await state.set_state(SellStates.game)
    await callback.message.answer("Выберите игру для объявления:", reply_markup=sell_games_kb())
    await callback.answer()


@router.message(Command("sell"))
async def sell_cmd(message: types.Message, state: FSMContext):
    await state.clear()
    await state.set_state(SellStates.game)
    await message.answer("Выберите игру для объявления:", reply_markup=sell_games_kb())


@router.callback_query(SellStates.game, F.data.startswith("sell:game:"))
async def sell_pick_game(callback: types.CallbackQuery, state: FSMContext):
    game = callback.data.split(":", 2)[2]
    await state.update_data(game=game)
    if game == "Матрешка РП":
        await state.set_state(SellStates.category)
        await callback.message.edit_text("Выберите категорию Матрешка РП:", reply_markup=matreshka_categories_kb())
    else:
        await state.set_state(SellStates.category)
        await callback.message.edit_text("Введите категорию текстом (например, Ножи/Оружие/Скины/Читы):")
    await callback.answer()


@router.callback_query(SellStates.category, F.data.startswith("sell:cat:"))
async def sell_pick_category_cb(callback: types.CallbackQuery, state: FSMContext):
    category = callback.data.split(":", 2)[2]
    await state.update_data(category=category)
    await state.set_state(SellStates.title)
    await callback.message.edit_text("Введите название товара:")
    await callback.answer()


@router.message(SellStates.category, F.text)
async def sell_pick_category_text(message: types.Message, state: FSMContext):
    category = message.text.strip()
    await state.update_data(category=category)
    await state.set_state(SellStates.title)
    await message.answer("Введите название товара:")


@router.message(SellStates.title, F.text)
async def sell_set_title(message: types.Message, state: FSMContext):
    title = message.text.strip()
    if len(title) < 2:
        await message.answer("Название слишком короткое, введите снова")
        return
    await state.update_data(title=title)
    await state.set_state(SellStates.description)
    await message.answer("Опишите товар (кратко):")


@router.message(SellStates.description, F.text)
async def sell_set_description(message: types.Message, state: FSMContext):
    description = message.text.strip()
    await state.update_data(description=description)
    await state.set_state(SellStates.price)
    await message.answer("Укажите цену (число, в рублях):")


@router.message(SellStates.price, F.text)
async def sell_set_price(message: types.Message, state: FSMContext):
    text = message.text.replace(",", ".").strip()
    try:
        price = float(text)
        if price <= 0:
            raise ValueError
    except Exception:
        await message.answer("Некорректная цена. Пример: 800 или 2400")
        return
    await state.update_data(price=price)
    await state.set_state(SellStates.delivery)
    await message.answer("Укажите способ передачи (например: в игре/аккаунт/ключ и т.п.):")


@router.message(SellStates.delivery, F.text)
async def sell_set_delivery(message: types.Message, state: FSMContext):
    delivery = message.text.strip()
    await state.update_data(delivery=delivery)

    data = await state.get_data()
    preview = (
        "Проверьте данные объявления:\n"
        f"Игра: {data.get('game')}\n"
        f"Категория: {data.get('category')}\n"
        f"Название: {data.get('title')}\n"
        f"Описание: {data.get('description')}\n"
        f"Цена: {data.get('price')} ₽\n"
        f"Передача: {data.get('delivery')}\n"
        "Опубликовать?"
    )
    await message.answer(preview, reply_markup=confirm_listing_kb())


@router.callback_query(F.data == "sell:confirm")
async def sell_confirm(callback: types.CallbackQuery, state: FSMContext):
    data = await state.get_data()
    try:
        listing_id = await db.create_listing(
            tg_id=callback.from_user.id,
            game=data.get("game"),
            category=data.get("category"),
            title=data.get("title"),
            description=data.get("description"),
            price=float(data.get("price")),
            delivery=data.get("delivery"),
        )
        await callback.message.edit_text(f"Объявление отправлено на модерацию. ID: {listing_id}")
    except Exception as e:
        logger.error(f"Failed to create listing for user {callback.from_user.id}: {e}")
        await callback.message.edit_text("Объявление сформировано, но БД недоступна — сохранение будет доступно после настройки БД.")
    await state.clear()
    await callback.answer()


@router.callback_query(F.data == "sell:cancel")
async def sell_cancel(callback: types.CallbackQuery, state: FSMContext):
    await state.clear()
    await callback.message.edit_text("Размещение отменено.")
    await callback.answer()


@router.callback_query(F.data == "sell:back_games")
async def sell_back_games(callback: types.CallbackQuery, state: FSMContext):
    await state.set_state(SellStates.game)
    await callback.message.edit_text("Выберите игру для объявления:", reply_markup=sell_games_kb())
    await callback.answer()


def _promo_btns(listing_id: int, can_promote: bool, game: str, seller_tg_id: int):
    b = InlineKeyboardBuilder()
    if can_promote:
        b.button(text="🚀 Поднять (24ч)", callback_data=f"seller:promote:{listing_id}")
    # Paid priority 30 RUB via channel
    b.button(text="💸 Приоритет 24ч (30 ₽)", callback_data=f"pay:promote:{listing_id}:{seller_tg_id}:{game}")
    b.button(text="⬅️ Назад", callback_data="seller:my:back")
    return b.as_markup()


@router.callback_query(F.data == "seller:my")
async def seller_my_listings(callback: types.CallbackQuery):
    try:
        rows = await db.list_my_listings(callback.from_user.id, limit=5, offset=0)
        allowance = await db.get_referral_allowance(callback.from_user.id)
        used = await db.get_used_promos(callback.from_user.id)
        remaining = max(allowance - used, 0)
    except Exception as e:
        logger.error(f"Failed to fetch listings for seller {callback.from_user.id}: {e}")
        await callback.answer("Ошибка загрузки объявлений. Попробуйте позже.", show_alert=True)
        return
    if not rows:
        await callback.message.edit_text("У вас пока нет объявлений. Нажмите \"🛍 Разместить товар\" в меню.")
        try:
            await callback.answer()
        except Exception:
            pass
        return
    lines = [f"Промо-бонусы: осталось {remaining}"]
    for r in rows:
        promo_flag = (r.get("promoted_until") and str(r["promoted_until"]))
        status = "🟢 Активно" if (r.get("promoted_until") and r["promoted_until"] > datetime.utcnow()) else "—"
        lines.append(
            f"ID {r['id']} | {r['game']} · {r['category']}\n{r['title']} — {r['price']} ₽\nПромо до: {promo_flag or '-'} {status}"
        )
    text = "\n\n".join(lines)
    # Показать кнопки к последнему объявлению как пример (упростим MVP)
    can_promote = remaining > 0
    kb = _promo_btns(rows[0]['id'], can_promote, rows[0]['game'], callback.from_user.id)
    try:
        await callback.message.edit_text(text, reply_markup=kb)
    except Exception:
        await callback.message.answer(text, reply_markup=kb)
    try:
        await callback.answer()
    except Exception:
        pass


@router.callback_query(F.data.startswith("seller:promote:"))
async def seller_promote(callback: types.CallbackQuery):
    try:
        listing_id = int(callback.data.split(":")[2])
    except Exception:
        await callback.answer("Ошибка параметров", show_alert=True)
        return
    try:
        res = await db.promote_listing(callback.from_user.id, listing_id, hours=24)
    except Exception:
        await callback.answer("Ошибка сервера", show_alert=True)
        return
    if res is None:
        await callback.answer("Можно продвигать только свои объявления", show_alert=True)
        return
    if res == "no_quota":
        await callback.answer("Нет доступных промо-бонусов. Приглашайте друзей, чтобы получить!", show_alert=True)
        return
    # Success
    await callback.answer("Объявление поднято на 24 часа!", show_alert=True)
    # Обновим экран
    await seller_my_listings(callback)
