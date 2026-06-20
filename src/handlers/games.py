from aiogram import Router, types, F
from src.keyboards.games_kb import games_keyboard
from src.keyboards.matreshka_kb import matreshka_categories_keyboard
from src.utils.helpers import safe_answer
from src.utils.messages import safe_edit_text

router = Router()


@router.callback_query(F.data.startswith("game:"))
async def on_game_selected(callback: types.CallbackQuery):
    game = callback.data.split(":", 1)[1]
    if game == "Матрешка РП":
        await safe_edit_text(
            callback.message,
            "Матрешка РП — выберите категорию:",
            reply_markup=matreshka_categories_keyboard(),
        )
    else:
        await safe_edit_text(
            callback.message,
            f"Вы выбрали: {game}. Раздел в разработке.",
            reply_markup=games_keyboard(),
        )
    await safe_answer(callback)


@router.callback_query(F.data == "back:games")
async def back_to_games(callback: types.CallbackQuery):
    await safe_edit_text(
        callback.message,
        "Выберите игру:",
        reply_markup=games_keyboard(),
    )
    await callback.answer()
