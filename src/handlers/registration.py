from aiogram import Router, types, F
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import StatesGroup, State
import re
import asyncio
import logging

from src.keyboards.common import cancel_reply_kb, share_phone_kb, confirm_inline_kb
from src.keyboards.cities_kb import cities_keyboard
from src.services.db_instance import db

logger = logging.getLogger(__name__)

router = Router()


class RegStates(StatesGroup):
    name = State()
    city = State()
    phone = State()


PHONE_RE = re.compile(r"^\+?\d{10,15}$")


@router.message(Command("register"))
async def cmd_register(message: types.Message, state: FSMContext):
    await state.clear()
    await state.set_state(RegStates.name)
    try:
        await db.upsert_user_basic(message.from_user.id, message.from_user.username)
    except Exception as e:
        logger.error(f"Failed to upsert user {message.from_user.id} during registration: {e}")
        await message.answer("Ошибка связи с базой данных. Попробуйте позже.")
        return
    await message.answer(
        "Введите ваше имя (или отправьте текущее):",
        reply_markup=cancel_reply_kb(),
    )


@router.callback_query(F.data == "reg:start")
async def reg_start_cb(callback: types.CallbackQuery, state: FSMContext):
    await state.clear()
    await state.set_state(RegStates.name)
    try:
        await db.upsert_user_basic(callback.from_user.id, callback.from_user.username)
    except Exception as e:
        logger.error(f"Failed to upsert user {callback.from_user.id} during registration: {e}")
        await callback.message.answer("Ошибка связи с базой данных. Попробуйте позже.")
        await callback.answer()
        return
    await callback.message.answer(
        "Введите ваше имя (или отправьте текущее):",
        reply_markup=cancel_reply_kb(),
    )
    await callback.answer()


@router.message(F.text == "❌ Отмена")
async def reg_cancel(message: types.Message, state: FSMContext):
    await state.clear()
    await message.answer("Регистрация отменена.", reply_markup=types.ReplyKeyboardRemove())


@router.callback_query(F.data == "reg:cancel")
async def reg_cancel_cb(callback: types.CallbackQuery, state: FSMContext):
    await state.clear()
    await callback.message.edit_text("Регистрация отменена.")
    await callback.answer()


@router.message(RegStates.name, F.text)
async def reg_set_name(message: types.Message, state: FSMContext):
    full_name = message.text.strip()
    if len(full_name) < 2:
        await message.answer("Имя слишком короткое. Введите корректное имя.")
        return
    await state.update_data(full_name=full_name)
    await state.set_state(RegStates.city)
    await message.answer(
        "Выберите город из списка или нажмите 'Другой':",
        reply_markup=types.ReplyKeyboardRemove(),
    )
    await message.answer("Популярные города:", reply_markup=cities_keyboard())


@router.callback_query(RegStates.city, F.data.startswith("city:"))
async def reg_set_city(callback: types.CallbackQuery, state: FSMContext):
    _, city = callback.data.split(":", 1)
    if city == "other":
        await callback.message.edit_text("Введите ваш город сообщением:")
        await state.set_state(RegStates.city)
    else:
        await state.update_data(city=city)
        await state.set_state(RegStates.phone)
        await callback.message.edit_text("Подтвердите номер телефона кнопкой ниже либо отправьте номер в формате +79991234567")
        await callback.message.answer("Подтвердите номер:", reply_markup=share_phone_kb())
    await callback.answer()


@router.message(RegStates.city, F.text)
async def reg_set_city_text(message: types.Message, state: FSMContext):
    city = message.text.strip()
    if len(city) < 2:
        await message.answer("Город слишком короткий. Введите корректно или нажмите ❌ Отмена.")
        return
    await state.update_data(city=city)
    await state.set_state(RegStates.phone)
    await message.answer("Подтвердите номер телефона кнопкой ниже либо отправьте номер в формате +79991234567", reply_markup=share_phone_kb())


@router.message(RegStates.phone, F.contact)
async def reg_set_phone_contact(message: types.Message, state: FSMContext):
    phone = message.contact.phone_number
    await _finalize_registration(message, state, phone)


@router.message(RegStates.phone, F.text)
async def reg_set_phone_text(message: types.Message, state: FSMContext):
    phone = message.text.strip()
    if not PHONE_RE.match(phone):
        await message.answer("Некорректный номер. Пример: +79991234567")
        return
    await _finalize_registration(message, state, phone)


async def _finalize_registration(message: types.Message, state: FSMContext, phone: str):
    data = await state.get_data()
    full_name = data.get("full_name")
    city = data.get("city")
    try:
        await db.update_user_profile(
            tg_id=message.from_user.id,
            full_name=full_name,
            city=city,
            phone_number=phone,
            status="pending",
        )
    except Exception as e:
        logger.error(f"Failed to save profile for user {message.from_user.id}: {e}")
        await state.clear()
        await message.answer(
            "Ошибка сохранения профиля. Попробуйте позже.",
            reply_markup=types.ReplyKeyboardRemove(),
        )
        return
    await state.clear()
    await message.answer(
        "Профиль отправлен на верификацию. Статус: 🟡 На проверке",
        reply_markup=types.ReplyKeyboardRemove(),
    )
    # Автоматическое одобрение через 15 секунд
    async def _auto_verify():
        try:
            await asyncio.sleep(15)
            await db.set_user_status(message.from_user.id, "verified")
            logging.info(f"Auto-verified user {message.from_user.id}")
            try:
                chat_id = message.chat.id if message.chat else message.from_user.id
                await message.bot.send_message(chat_id, "✅ Верификация завершена автоматически. Статус: 🟢 Верифицированный")
            except Exception:
                logging.exception("Failed to send auto-verify notification")
        except Exception:
            # Log failures to help debugging
            logging.exception("Auto-verify task failed")
    try:
        asyncio.create_task(_auto_verify())
    except Exception:
        logging.exception("Failed to schedule auto-verify task")
