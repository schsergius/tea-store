from aiogram import Router, F
from aiogram.types import CallbackQuery
from aiogram.fsm.context import FSMContext
from app.bot.states import BotStates
from app.bot.keyboards import categories_keyboard, back_to_main
from app.core.database import AsyncSessionLocal
from app.models.store import Store
from app.models.category import Category
from app.models.user import User
from sqlalchemy import select

router = Router()


@router.callback_query(F.data.startswith("store:"))
async def cb_select_store(callback: CallbackQuery, state: FSMContext):
    store_id = callback.data.split(":", 1)[1]
    async with AsyncSessionLocal() as session:
        result = await session.execute(select(User).where(User.telegram_id == str(callback.from_user.id)))
        user = result.scalar_one_or_none()
        if user:
            user.selected_store_id = store_id
            await session.flush()
        result2 = await session.execute(select(Store).where(Store.id == store_id))
        store = result2.scalar_one_or_none()
        result3 = await session.execute(select(Category).where(Category.is_active == True).order_by(Category.sort_order))
        categories = result3.scalars().all()
    await state.update_data(store_id=store_id)
    await state.set_state(BotStates.viewing_catalog)
    text = (
        f"Магазин: {store.name if store else ''}\n"
        f"Адрес: {store.address if store else ''}\n"
        f"{store.working_hours if store else ''}\n\n"
        "Выберите категорию:"
    )
    await callback.message.edit_text(text, reply_markup=categories_keyboard(categories))
    await callback.answer()


@router.callback_query(F.data == "store_info")
async def cb_store_info(callback: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    store_id = data.get("store_id")
    async with AsyncSessionLocal() as session:
        result = await session.execute(select(Store).where(Store.id == store_id)) if store_id else None
        store = result.scalar_one_or_none() if result else None
    if not store:
        await callback.answer("Магазин не выбран", show_alert=True)
        return
    text = (
        f"{store.name}\n"
        f"Город: {store.city.name if store.city else ''}\n"
        f"Адрес: {store.address}\n"
        f"Телефон: {store.phone or '—'}\n"
        f"Режим работы: {store.working_hours}\n"
        f"{store.description or ''}"
    )
    await callback.message.edit_text(text, reply_markup=back_to_main())
    await callback.answer()
