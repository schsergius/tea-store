from fastapi import APIRouter, Depends, Query
from app.api.deps import get_db_session, get_current_admin
from app.models.order import Order
from app.models.product import Product
from app.models.store import Store
from app.models.inventory import Inventory
from app.schemas.settings import StatsOut
from sqlalchemy import select, func
from datetime import datetime, timedelta

router = APIRouter()


@router.get("", response_model=StatsOut)
async def stats(session=Depends(get_db_session), admin=Depends(get_current_admin)):
    total_orders = await session.execute(select(func.count()).select_from(Order))
    paid_orders = await session.execute(select(func.count()).select_from(Order).where(Order.payment_status == "paid"))
    revenue = await session.execute(select(func.coalesce(func.sum(Order.total), 0)).select_from(Order).where(Order.payment_status == "paid"))
    total_products = await session.execute(select(func.count()).select_from(Product))
    total_stores = await session.execute(select(func.count()).select_from(Store))
    low_stock = await session.execute(select(func.count()).select_from(Inventory).where(Inventory.quantity <= Inventory.min_stock_alert))
    recent = await session.execute(select(Order).order_by(Order.created_at.desc()).limit(10))
    return StatsOut(
        total_orders=total_orders.scalar_one(),
        paid_orders=paid_orders.scalar_one(),
        revenue=float(revenue.scalar_one() or 0),
        total_products=total_products.scalar_one(),
        low_stock_products=low_stock.scalar_one(),
        total_stores=total_stores.scalar_one(),
        recent_orders=[{"id": str(o.id), "number": o.order_number, "status": o.status, "total": float(o.total)} for o in recent.scalars().all()],
        sales_by_day=[],
    )
