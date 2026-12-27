from fastapi import APIRouter, Depends, HTTPException, Query
from app.api.deps import get_db_session, get_current_admin
from app.models.order import Order
from app.models.order_item import OrderItem
from app.schemas.order import OrderOut, OrderCreate, OrderStatusTransition
from app.services.order_service import OrderService
from app.services.inventory_service import InventoryService
from app.models.user import User
from app.models.store import Store
from sqlalchemy import select, func
from uuid import UUID

router = APIRouter()


@router.post("", response_model=OrderOut)
async def create_order(data: OrderCreate, session=Depends(get_db_session)):
    svc_inv = InventoryService(session)
    svc_order = OrderService(session, svc_inv)
    try:
        order = await svc_order.create_order_from_cart(data.user_id, data.store_id, data.currency)
    except ValueError as e:
        raise HTTPException(400, str(e))
    await session.flush()
    await session.refresh(order)
    return order


@router.get("", response_model=list[OrderOut])
async def list_orders(session=Depends(get_db_session), store_id: UUID | None = Query(None),
                      status: str | None = Query(None), q: str | None = Query(None),
                      admin=Depends(get_current_admin)):
    stmt = select(Order)
    if store_id:
        stmt = stmt.where(Order.store_id == store_id)
    if status:
        stmt = stmt.where(Order.status == status)
    if q:
        stmt = stmt.where(Order.order_number.ilike(f"%{q}%"))
    result = await session.execute(stmt.order_by(Order.created_at.desc()))
    return result.scalars().all()


@router.get("/{order_id}", response_model=OrderOut)
async def get_order(order_id: UUID, session=Depends(get_db_session), admin=Depends(get_current_admin)):
    result = await session.execute(select(Order).where(Order.id == order_id))
    order = result.scalar_one_or_none()
    if not order:
        raise HTTPException(404, "Заказ не найден")
    return order


@router.patch("/{order_id}/status")
async def transition_order_status(order_id: UUID, data: OrderStatusTransition, session=Depends(get_db_session), admin=Depends(get_current_admin)):
    result = await session.execute(select(Order).where(Order.id == order_id))
    order = result.scalar_one_or_none()
    if not order:
        raise HTTPException(404, "Заказ не найден")
    svc_inv = InventoryService(session)
    svc_order = OrderService(session, svc_inv)
    try:
        order = await svc_order.transition_status(order, data.to_status, data.comment, admin.id)
    except ValueError as e:
        raise HTTPException(400, str(e))
    await session.flush()
    return order


@router.post("/{order_id}/cancel")
async def cancel_order(order_id: UUID, session=Depends(get_db_session), admin=Depends(get_current_admin)):
    result = await session.execute(select(Order).where(Order.id == order_id))
    order = result.scalar_one_or_none()
    if not order:
        raise HTTPException(404, "Заказ не найден")
    svc_inv = InventoryService(session)
    svc_order = OrderService(session, svc_inv)
    try:
        await svc_order.cancel_order_and_release(order, "Отменено администратором")
    except ValueError as e:
        raise HTTPException(400, str(e))
    await session.flush()
    return {"ok": True}
