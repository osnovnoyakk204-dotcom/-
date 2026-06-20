from aiogram import Router, types, F
from aiogram.exceptions import TelegramBadRequest
from src.keyboards.games_kb import games_keyboard
from src.keyboards.matreshka_kb import matreshka_categories_keyboard
from src.utils.helpers import safe_answer

router = Router()


@router.callback_query(F.data.startswith("game:"))
async def on_game_selected(callback: types.CallbackQuery):
    game = callback.data.split(":", 1)[1]
    if game == "Матрешка РП":
        try:
            await callback.message.edit_text(
                "Матрешка РП — выберите категорию:",
                reply_markup=matreshka_categories_keyboard(),
            )
        except TelegramBadRequest as e:
            # Ignore 'message is not modified'
            if "message is not modified" not in str(e):
                raise
    else:
        try:
            await callback.message.edit_text(
                f"Вы выбрали: {game}. Раздел в разработке.",
                reply_markup=games_keyboard(),
            )
        except TelegramBadRequest as e:
            if "message is not modified" not in str(e):
                raise
    await safe_answer(callback)


@router.callback_query(F.data == "back:games")
async def back_to_games(callback: types.CallbackQuery):
    try:
        await callback.message.edit_text(
            "Выберите игру:",
            reply_markup=games_keyboard(),
        )
    except TelegramBadRequest as e:
        if "message is not modified" not in str(e):
            raise
    await callback.answer()
