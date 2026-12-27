from aiogram import Router, F
from aiogram.types import CallbackQuery, Message
from aiogram.fsm.context import FSMContext
from app.bot.keyboards import back_to_main
from app.bot.states import BotStates

router = Router()


@router.callback_query(F.data == "support")
async def cb_support(callback: CallbackQuery, state: FSMContext):
    text = ("Поддержка\n\n"
            "Напишите ваш вопрос, и мы ответим в ближайшее время.\n"
            "Укажите номер заказа, если вопрос по конкретному заказу.")
    await state.set_state(BotStates.viewing_orders)
    await callback.message.edit_text(text, reply_markup=back_to_main())
    await callback.answer()


@router.message(BotStates.viewing_orders)
async def support_message(message: Message, state: FSMContext):
    await message.answer("Ваше сообщение передано в поддержку. Спасибо!", reply_markup=back_to_main())
    await state.set_state(BotStates.start)
