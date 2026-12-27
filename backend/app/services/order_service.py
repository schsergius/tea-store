from app.models.order import Order
from app.models.order_item import OrderItem
from app.models.order_status_history import OrderStatusHistory
from app.models.product_variant import ProductVariant
from app.models.product import Product
from app.core.database import AsyncSessionLocal
from sqlalchemy import select
from sqlalchemy.orm import selectinload
import uuid
from datetime import datetime, timezone


class OrderService:
    def __init__(self, session: AsyncSessionLocal, inventory_service):
        self.session = session
        self.inventory_service = inventory_service

    async def create_order_from_cart(self, user_id: uuid.UUID, store_id: uuid.UUID, currency: str = "USDT"):
        from app.services.cart_service import CartService
        cart_svc = CartService(self.session)
        cart = await cart_svc.get_cart(user_id)
        if not cart or not cart.items:
            raise ValueError("Корзина пуста")
        subtotal = 0
        items = []
        for ci in cart.items:
            available = await self.inventory_service.get_available(store_id, ci.variant_id)
            if ci.quantity > available:
                raise ValueError(f"Недостаточно товара {ci.variant_id}: доступно {available}")
            var_result = await self.session.execute(select(ProductVariant).where(ProductVariant.id == ci.variant_id))
            variant = var_result.scalar_one()
            prod_result = await self.session.execute(select(Product).where(Product.id == variant.product_id))
            product = prod_result.scalar_one()
            line = variant.price * ci.quantity
            subtotal += line
            items.append((variant, product, ci.quantity, line))
        order_number = "T" + datetime.now(timezone.utc).strftime("%Y%m%d%H%M%S") + uuid.uuid4().hex[:4].upper()
        order = Order(
            order_number=order_number,
            user_id=user_id,
            store_id=store_id,
            currency=currency,
            subtotal=subtotal,
            total=subtotal,
            status="pending_payment",
            payment_status="unpaid",
        )
        self.session.add(order)
        await self.session.flush()
        for variant, product, qty, line in items:
            ok = await self.inventory_service.reserve(store_id, variant.id, qty, str(order.id))
            if not ok:
                raise ValueError(f"Не удалось зарезервировать {product.name}")
            oi = OrderItem(
                order_id=order.id,
                variant_id=variant.id,
                product_name=product.name,
                variant_name=variant.name,
                weight_grams=variant.weight_grams,
                quantity=qty,
                unit_price=variant.price,
                total_price=line,
            )
            self.session.add(oi)
        self.session.add(OrderStatusHistory(order_id=order.id, to_status="pending_payment", comment="Создан заказ"))
        await self.session.flush()
        await self.session.refresh(order)
        await cart_svc.clear(user_id)
        return order

    async def transition_status(self, order: Order, to_status: str, comment: str | None = None, admin_id: uuid.UUID | None = None):
        from_status = order.status
        order.status = to_status
        if to_status == "paid":
            order.payment_status = "paid"
            order.paid_at = datetime.now(timezone.utc).isoformat()
        self.session.add(OrderStatusHistory(order_id=order.id, from_status=from_status, to_status=to_status, changed_by_admin_id=admin_id, comment=comment))
        await self.session.flush()
        await self.session.refresh(order)
        return order

    async def cancel_order_and_release(self, order: Order, comment: str | None = None):
        if order.status in ("completed", "cancelled", "refunded"):
            raise ValueError("Нельзя отменить заказ в этом статусе")
        result = await self.session.execute(
            select(Order).where(Order.id == order.id).options(selectinload(Order.items))
        )
        order = result.scalar_one()
        for oi in order.items:
            await self.inventory_service.release_reserve(order.store_id, oi.variant_id, oi.quantity, str(order.id))
        await self.transition_status(order, "cancelled", comment=comment)
        return order
