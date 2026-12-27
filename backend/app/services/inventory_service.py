"""Сервис управления складскими остатками и резервированием (атомарно)."""
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.dialects.postgresql import insert as pg_insert
from app.models.inventory import Inventory
from app.models.inventory_movement import InventoryMovement
from app.models.product_variant import ProductVariant
from app.models.store import Store
from app.core.database import AsyncSessionLocal
import uuid
from datetime import datetime, timezone


class InventoryError(Exception):
    pass


class InventoryService:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_available(self, store_id: uuid.UUID, variant_id: uuid.UUID) -> int:
        result = await self.session.execute(
            select(Inventory).where(
                Inventory.store_id == store_id,
                Inventory.variant_id == variant_id,
            )
        )
        inv = result.scalar_one_or_none()
        if not inv:
            return 0
        return inv.available

    async def reserve(self, store_id: uuid.UUID, variant_id: uuid.UUID, quantity: int, order_reference: str) -> bool:
        """Атомарно резервирует товар. Возвращает True если успешно."""
        if quantity <= 0:
            return False
        async with self.session.begin_nested():
            result = await self.session.execute(
                select(Inventory).where(
                    Inventory.store_id == store_id,
                    Inventory.variant_id == variant_id,
                ).with_for_update()
            )
            inv = result.scalar_one_or_none()
            if not inv:
                inv = Inventory(
                    store_id=store_id,
                    variant_id=variant_id,
                    quantity=0,
                    reserved_quantity=0,
                )
                self.session.add(inv)
                await self.session.flush()
            if inv.available < quantity:
                return False
            before_qty = inv.quantity
            before_res = inv.reserved_quantity
            inv.reserved_quantity += quantity
            await self.session.flush()
            self.session.add(
                InventoryMovement(
                    inventory_id=inv.id,
                    movement_type="reserve",
                    quantity=quantity,
                    quantity_before=before_qty,
                    quantity_after=inv.quantity,
                    reserved_before=before_res,
                    reserved_after=inv.reserved_quantity,
                    reason="order_reserve",
                    reference_type="order",
                    reference_id=order_reference,
                )
            )
        return True

    async def release_reserve(self, store_id: uuid.UUID, variant_id: uuid.UUID, quantity: int, order_reference: str) -> bool:
        """Снимает резерв."""
        if quantity <= 0:
            return False
        async with self.session.begin_nested():
            result = await self.session.execute(
                select(Inventory).where(
                    Inventory.store_id == store_id,
                    Inventory.variant_id == variant_id,
                ).with_for_update()
            )
            inv = result.scalar_one_or_none()
            if not inv or inv.reserved_quantity < quantity:
                return False
            before_res = inv.reserved_quantity
            inv.reserved_quantity -= quantity
            await self.session.flush()
            self.session.add(
                InventoryMovement(
                    inventory_id=inv.id,
                    movement_type="release",
                    quantity=quantity,
                    quantity_before=inv.quantity,
                    quantity_after=inv.quantity,
                    reserved_before=before_res,
                    reserved_after=inv.reserved_quantity,
                    reason="order_release",
                    reference_type="order",
                    reference_id=order_reference,
                )
            )
        return True

    async def consume_reserved(self, store_id: uuid.UUID, variant_id: uuid.UUID, quantity: int, order_reference: str) -> bool:
        """Списывает зарезервированное количество (выдача товара после оплаты)."""
        if quantity <= 0:
            return False
        async with self.session.begin_nested():
            result = await self.session.execute(
                select(Inventory).where(
                    Inventory.store_id == store_id,
                    Inventory.variant_id == variant_id,
                ).with_for_update()
            )
            inv = result.scalar_one_or_none()
            if not inv or inv.reserved_quantity < quantity:
                return False
            before_qty = inv.quantity
            before_res = inv.reserved_quantity
            inv.quantity -= quantity
            inv.reserved_quantity -= quantity
            await self.session.flush()
            self.session.add(
                InventoryMovement(
                    inventory_id=inv.id,
                    movement_type="out",
                    quantity=quantity,
                    quantity_before=before_qty,
                    quantity_after=inv.quantity,
                    reserved_before=before_res,
                    reserved_after=inv.reserved_quantity,
                    reason="order_fulfill",
                    reference_type="order",
                    reference_id=order_reference,
                )
            )
        return True

    async def adjust_stock(
        self,
        store_id: uuid.UUID,
        variant_id: uuid.UUID,
        delta: int,
        reason: str,
        reference_type: str | None = None,
        reference_id: str | None = None,
        admin_id: uuid.UUID | None = None,
    ) -> Inventory:
        async with self.session.begin_nested():
            result = await self.session.execute(
                select(Inventory).where(
                    Inventory.store_id == store_id,
                    Inventory.variant_id == variant_id,
                ).with_for_update()
            )
            inv = result.scalar_one_or_none()
            if not inv:
                inv = Inventory(store_id=store_id, variant_id=variant_id, quantity=0, reserved_quantity=0)
                self.session.add(inv)
                await self.session.flush()
            new_qty = inv.quantity + delta
            if new_qty < 0:
                raise InventoryError("Недостаточно остатка для списания")
            before_qty = inv.quantity
            before_res = inv.reserved_quantity
            inv.quantity = new_qty
            await self.session.flush()
            self.session.add(
                InventoryMovement(
                    inventory_id=inv.id,
                    movement_type="adjust",
                    quantity=abs(delta),
                    quantity_before=before_qty,
                    quantity_after=inv.quantity,
                    reserved_before=before_res,
                    reserved_after=inv.reserved_quantity,
                    reason=reason,
                    reference_type=reference_type,
                    reference_id=reference_id,
                    created_by_admin_id=admin_id,
                )
            )
        return inv

    async def transfer_stock(
        self,
        from_store_id: uuid.UUID,
        to_store_id: uuid.UUID,
        variant_id: uuid.UUID,
        quantity: int,
        reason: str,
        admin_id: uuid.UUID | None = None,
    ):
        # Списываем у донора
        await self.adjust_stock(from_store_id, variant_id, -quantity, reason, "transfer", str(to_store_id), admin_id)
        # Прибавляем получателю
        await self.adjust_stock(to_store_id, variant_id, quantity, reason, "transfer", str(from_store_id), admin_id)

    async def get_low_stock(self, store_id: uuid.UUID | None = None):
        stmt = select(Inventory).where(Inventory.quantity <= Inventory.min_stock_alert)
        if store_id:
            stmt = stmt.where(Inventory.store_id == store_id)
        result = await self.session.execute(stmt)
        return result.scalars().all()

    async def get_inventory_for_store(self, store_id: uuid.UUID):
        result = await self.session.execute(
            select(Inventory).where(Inventory.store_id == store_id)
        )
        return result.scalars().all()
