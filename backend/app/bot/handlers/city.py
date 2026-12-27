from aiogram import Router, F
from aiogram.types import CallbackQuery
from aiogram.fsm.context import FSMContext
from app.bot.states import BotStates
from app.bot.keyboards import cities_keyboard, stores_keyboard, main_menu
from app.core.database import AsyncSessionLocal
from app.models.city import City
from app.models.store import Store
from app.models.user import User
from sqlalchemy import select

router = Router()


@router.callback_query(F.data == "choose_city")
async def cb_choose_city(callback: CallbackQuery, state: FSMContext):
    async with AsyncSessionLocal() as session:
        result = await session.execute(select(City).where(City.is_active == True).order_by(City.sort_order))
        cities = result.scalars().all()
    await state.set_state(BotStates.choosing_city)
    await callback.message.edit_text("Выберите город:", reply_markup=cities_keyboard(cities))
    await callback.answer()


@router.callback_query(F.data.startswith("city:"))
async def cb_select_city(callback: CallbackQuery, state: FSMContext):
    city_id = callback.data.split(":", 1)[1]
    async with AsyncSessionLocal() as session:
        result = await session.execute(select(User).where(User.telegram_id == str(callback.from_user.id)))
        user = result.scalar_one_or_none()
        if user:
            user.selected_city_id = city_id
            user.selected_store_id = None
            await session.flush()
        result2 = await session.execute(select(Store).where(Store.city_id == city_id, Store.is_active == True).order_by(Store.sort_order))
        stores = result2.scalars().all()
    await state.update_data(city_id=city_id)
    if len(stores) == 1:
        await state.update_data(store_id=str(stores[0].id))
        await state.set_state(BotStates.start)
        await callback.message.edit_text(
            f"Город выбран. Магазин: {stores[0].name}\n{stores[0].address}\n{stores[0].working_hours}",
            reply_markup=main_menu(),
        )
    else:
        await state.set_state(BotStates.choosing_store)
        await callback.message.edit_text("Выберите магазин:", reply_markup=stores_keyboard(stores))
    await callback.answer()
