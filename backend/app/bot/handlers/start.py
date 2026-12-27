from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters import CommandStart, Command
from aiogram.fsm.context import FSMContext
from app.bot.states import BotStates
from app.bot.keyboards import main_menu, cities_keyboard, back_to_main
from app.core.database import AsyncSessionLocal
from app.models.user import User
from app.models.city import City
from sqlalchemy import select

router = Router()


async def get_or_create_user(session, tg_user):
    result = await session.execute(select(User).where(User.telegram_id == str(tg_user.id)))
    user = result.scalar_one_or_none()
    if not user:
        user = User(telegram_id=str(tg_user.id), username=tg_user.username, first_name=tg_user.first_name, last_name=tg_user.last_name)
        session.add(user)
        await session.flush()
        await session.refresh(user)
    return user


@router.message(CommandStart())
async def cmd_start(message: Message, state: FSMContext):
    async with AsyncSessionLocal() as session:
        user = await get_or_create_user(session, message.from_user)
        await state.set_state(BotStates.start)
        await state.update_data(user_id=str(user.id))
    if not user.selected_city_id:
        async with AsyncSessionLocal() as session:
            result = await session.execute(select(City).where(City.is_active == True).order_by(City.sort_order))
            cities = result.scalars().all()
        if not cities:
            await message.answer("Города пока не добавлены. Обратитесь в поддержку.")
            return
        await state.set_state(BotStates.choosing_city)
        await message.answer("Добро пожаловать! Выберите город:", reply_markup=cities_keyboard(cities))
    else:
        await message.answer("Главное меню:", reply_markup=main_menu())


@router.message(Command("menu"))
async def cmd_menu(message: Message, state: FSMContext):
    await state.set_state(BotStates.start)
    await message.answer("Главное меню:", reply_markup=main_menu())


@router.callback_query(F.data == "back:main")
async def cb_back_main(callback: CallbackQuery, state: FSMContext):
    await state.set_state(BotStates.start)
    await callback.message.edit_text("Главное меню:", reply_markup=main_menu())
    await callback.answer()
