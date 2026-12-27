from fastapi import APIRouter, Depends, HTTPException
from app.api.deps import get_db_session
from app.models.user import User
from app.services.cart_service import CartService
from app.schemas.cart import CartItemUpdate, AddToCart
from sqlalchemy import select
from uuid import UUID

router = APIRouter()


@router.get("/{user_id}")
async def get_cart(user_id: UUID, session=Depends(get_db_session)):
    from app.models.cart import Cart
    result = await session.execute(select(Cart).where(Cart.user_id == user_id))
    cart = result.scalar_one_or_none()
    if not cart:
        return {"items": [], "total": 0, "item_count": 0}
    return {"id": str(cart.id), "store_id": str(cart.store_id) if cart.store_id else None, "items": []}


@router.post("/{user_id}/items")
async def add_to_cart(user_id: UUID, data: AddToCart, session=Depends(get_db_session)):
    result = await session.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(404, "Пользователь не найден")
    svc = CartService(session)
    try:
        await svc.add_item(user_id, data.variant_id, data.quantity, user.selected_store_id)
    except ValueError as e:
        raise HTTPException(400, str(e))
    await session.flush()
    return {"ok": True}


@router.patch("/{user_id}/items/{variant_id}")
async def update_cart_item(user_id: UUID, variant_id: UUID, data: CartItemUpdate, session=Depends(get_db_session)):
    result = await session.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(404, "Пользователь не найден")
    svc = CartService(session)
    try:
        await svc.set_quantity(user_id, variant_id, data.quantity, user.selected_store_id)
    except ValueError as e:
        raise HTTPException(400, str(e))
    await session.flush()
    return {"ok": True}


@router.delete("/{user_id}/items/{variant_id}")
async def remove_cart_item(user_id: UUID, variant_id: UUID, session=Depends(get_db_session)):
    svc = CartService(session)
    await svc.remove_item(user_id, variant_id)
    await session.flush()
    return {"ok": True}


@router.delete("/{user_id}")
async def clear_cart(user_id: UUID, session=Depends(get_db_session)):
    svc = CartService(session)
    await svc.clear(user_id)
    await session.flush()
    return {"ok": True}
