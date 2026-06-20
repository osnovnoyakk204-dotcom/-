from aiogram import types
from aiogram.dispatcher import Dispatcher
from aiogram.contrib.fsm_storage.memory import MemoryStorage

from keyboards.profile_kb import profile_keyboard
from services.db import get_user_profile, update_user_profile

async def view_profile(message: types.Message):
    user_id = message.from_user.id
    profile_data = await get_user_profile(user_id)

    if profile_data:
        await message.answer(
            f"👤 Ваш профиль:\n"
            f"Имя: {profile_data['name']}\n"
            f"Город: {profile_data['city']}\n"
            f"Статус: {profile_data['status']}",
            reply_markup=profile_keyboard()
        )
    else:
        await message.answer("Профиль не найден. Пожалуйста, зарегистрируйтесь.")

async def edit_profile(message: types.Message):
    user_id = message.from_user.id
    await message.answer("Введите новое имя:")
    # Here you would typically set up a state to capture the new name

async def save_profile_changes(message: types.Message):
    user_id = message.from_user.id
    new_name = message.text
    await update_user_profile(user_id, new_name)
    await message.answer("Ваш профиль успешно обновлён!", reply_markup=profile_keyboard())

def register_profile_handlers(dp: Dispatcher):
    dp.register_message_handler(view_profile, commands=['profile'])
    dp.register_message_handler(edit_profile, commands=['edit_profile'])
    dp.register_message_handler(save_profile_changes, state='*')  # Adjust state as needed