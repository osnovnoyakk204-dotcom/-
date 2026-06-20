import logging
from aiogram import Router, types, F
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import StatesGroup, State

from src.keyboards.payments_kb import payment_games_kb, proof_skip_kb
from src.services.db_instance import db

logger = logging.getLogger(__name__)

router = Router()


class PayStates(StatesGroup):
    game = State()
    amount = State()
    proof = State()


def _channel_for_game(game: str) -> tuple[str, str]:
    # returns (channel_key, tg_handle)
    if game == "Матрешка РП":
        return ("alyans", "@alyans_grup")
    return ("b013s", "@b_013_s")


@router.message(Command("pay"))
async def pay_cmd(message: types.Message, state: FSMContext):
    await state.clear()
    await state.set_state(PayStates.game)
    await message.answer("Выберите игру для оплаты:", reply_markup=payment_games_kb())


@router.callback_query(F.data.startswith("pay:start:"))
async def pay_start_from_listing(callback: types.CallbackQuery, state: FSMContext):
    # pay:start:listing_id:seller_tg_id:game
    parts = callback.data.split(":", 3)
    try:
        listing_id = int(parts[2])
        seller_tg_id = int(parts[3].split(":")[0]) if ":" in parts[3] else int(parts[3])
        # game may contain colons if mis-split; safer to rebuild from original data after 3rd colon
        game = callback.data.split(":", 4)[-1]
    except Exception:
        await callback.answer("Ошибка параметров оплаты", show_alert=True)
        return
    channel, handle = _channel_for_game(game)
    await state.clear()
    await state.set_state(PayStates.amount)
    await state.update_data(game=game, channel=channel, listing_id=listing_id, seller_tg_id=seller_tg_id)
    await callback.message.edit_text(
        f"Игра: {game}\n\n"
        f"💸 Оплата через: {handle}\n"
        f"Отправьте сумму оплаты (в рублях):"
    )
    try:
        await callback.answer()
    except Exception:
        pass


@router.callback_query(F.data.startswith("pay:promote:"))
async def pay_promote(callback: types.CallbackQuery, state: FSMContext):
    # pay:promote:listing_id:seller_tg_id:game
    parts = callback.data.split(":", 3)
    try:
        listing_id = int(parts[2])
        seller_tg_id = int(parts[3].split(":")[0]) if ":" in parts[3] else int(parts[3])
        game = callback.data.split(":", 4)[-1]
    except Exception:
        await callback.answer("Ошибка параметров", show_alert=True)
        return
    channel, handle = _channel_for_game(game)
    await state.clear()
    await state.set_state(PayStates.proof)
    await state.update_data(game=game, channel=channel, listing_id=listing_id, seller_tg_id=seller_tg_id, amount=30.0)
    await callback.message.edit_text(
        f"Приоритет объявления на 24 часа — 30 ₽\n\n"
        f"Игра: {game}\n"
        f"Оплата через: {handle}\n\n"
        f"Загрузите скрин/документ подтверждения или нажмите Пропустить",
        reply_markup=proof_skip_kb(),
    )
    try:
        await callback.answer()
    except Exception:
        pass


@router.callback_query(F.data == "pay:cancel")
async def pay_cancel(callback: types.CallbackQuery, state: FSMContext):
    await state.clear()
    await callback.message.edit_text("Оплата отменена.")
    try:
        await callback.answer()
    except Exception:
        pass


@router.callback_query(PayStates.game, F.data.startswith("pay:game:"))
async def pay_pick_game(callback: types.CallbackQuery, state: FSMContext):
    game = callback.data.split(":", 2)[2]
    channel, handle = _channel_for_game(game)
    await state.update_data(game=game, channel=channel)
    await state.set_state(PayStates.amount)
    await callback.message.edit_text(
        f"Игра: {game}\n\n"
        f"💸 Оплата через: {handle}\n"
        f"Отправьте сумму оплаты (в рублях):"
    )
    try:
        await callback.answer()
    except Exception:
        pass


@router.message(PayStates.amount, F.text)
async def pay_set_amount(message: types.Message, state: FSMContext):
    txt = message.text.replace(",", ".").strip()
    try:
        amount = float(txt)
        if amount <= 0:
            raise ValueError
    except Exception:
        await message.answer("Некорректная сумма. Пример: 800 или 2400")
        return
    await state.update_data(amount=amount)
    await state.set_state(PayStates.proof)
    await message.answer("Загрузите скриншот/документ чека или нажмите Пропустить", reply_markup=proof_skip_kb())


@router.callback_query(PayStates.proof, F.data == "pay:skip_proof")
async def pay_skip_proof(callback: types.CallbackQuery, state: FSMContext):
    data = await state.get_data()
    try:
        payment_id = await db.create_payment(
            tg_id=callback.from_user.id,
            game=data.get("game"),
            amount=float(data.get("amount")),
            proof_file_id=None,
            channel=data.get("channel"),
            listing_id=data.get("listing_id"),
            seller_tg_id=data.get("seller_tg_id"),
        )
        await callback.message.edit_text(f"Заявка на оплату отправлена. Номер: {payment_id}. Ожидайте подтверждения админом.")
    except Exception as e:
        logger.error(f"Failed to create payment for user {callback.from_user.id}: {e}")
        await callback.message.edit_text("Заявка сформирована, но БД недоступна. Попробуйте позже.")
    await state.clear()
    try:
        await callback.answer()
    except Exception:
        pass


@router.message(PayStates.proof, F.photo)
async def pay_set_proof_photo(message: types.Message, state: FSMContext):
    data = await state.get_data()
    file_id = message.photo[-1].file_id
    try:
        payment_id = await db.create_payment(
            tg_id=message.from_user.id,
            game=data.get("game"),
            amount=float(data.get("amount")),
            proof_file_id=file_id,
            channel=data.get("channel"),
            listing_id=data.get("listing_id"),
            seller_tg_id=data.get("seller_tg_id"),
        )
        await message.answer(f"Заявка на оплату отправлена. Номер: {payment_id}. Ожидайте подтверждения админом.")
    except Exception as e:
        logger.error(f"Failed to create payment (photo proof) for user {message.from_user.id}: {e}")
        await message.answer("Заявка сформирована, но БД недоступна. Попробуйте позже.")
    await state.clear()


@router.message(PayStates.proof, F.document)
async def pay_set_proof_doc(message: types.Message, state: FSMContext):
    data = await state.get_data()
    file_id = message.document.file_id
    try:
        payment_id = await db.create_payment(
            tg_id=message.from_user.id,
            game=data.get("game"),
            amount=float(data.get("amount")),
            proof_file_id=file_id,
            channel=data.get("channel"),
            listing_id=data.get("listing_id"),
            seller_tg_id=data.get("seller_tg_id"),
        )
        await message.answer(f"Заявка на оплату отправлена. Номер: {payment_id}. Ожидайте подтверждения админом.")
    except Exception as e:
        logger.error(f"Failed to create payment (doc proof) for user {message.from_user.id}: {e}")
        await message.answer("Заявка сформирована, но БД недоступна. Попробуйте позже.")
    await state.clear()
