from fastapi import APIRouter, Depends, HTTPException
from app.api.deps import get_db_session, get_current_admin
from app.models.inventory import Inventory
from app.schemas.inventory import StockAdjustment, StockTransfer
from app.services.inventory_service import InventoryService
from sqlalchemy import select
from uuid import UUID

router = APIRouter()


@router.get("")
async def list_inventory(session=Depends(get_db_session), store_id: UUID | None = None,
                         admin=Depends(get_current_admin)):
    stmt = select(Inventory)
    if store_id:
        stmt = stmt.where(Inventory.store_id == store_id)
    result = await session.execute(stmt)
    items = result.scalars().all()
    out = []
    for i in items:
        out.append({
            "id": str(i.id),
            "store_id": str(i.store_id),
            "variant_id": str(i.variant_id),
            "quantity": i.quantity,
            "reserved_quantity": i.reserved_quantity,
            "available": max(0, i.quantity - i.reserved_quantity),
            "min_stock_alert": i.min_stock_alert,
        })
    return out


@router.post("/adjust")
async def adjust(data: StockAdjustment, session=Depends(get_db_session), admin=Depends(get_current_admin)):
    svc = InventoryService(session)
    inv_result = await session.execute(select(Inventory).where(Inventory.variant_id == data.variant_id))
    inv = inv_result.scalar_one_or_none()
    if not inv:
        raise HTTPException(404, "Остаток не найден")
    try:
        await svc.adjust_stock(inv.store_id, data.variant_id, data.quantity, data.reason, data.reference_type, data.reference_id, admin.id)
    except ValueError as e:
        raise HTTPException(400, str(e))
    await session.flush()
    return {"ok": True}


@router.post("/transfer")
async def transfer(data: StockTransfer, session=Depends(get_db_session), admin=Depends(get_current_admin)):
    svc = InventoryService(session)
    try:
        await svc.transfer_stock(data.from_store_id, data.to_store_id, data.variant_id, data.quantity, data.reason, admin.id)
    except ValueError as e:
        raise HTTPException(400, str(e))
    await session.flush()
    return {"ok": True}
