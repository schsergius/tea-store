from app.models.cart import Cart
from app.models.cart_item import CartItem
from app.models.product_variant import ProductVariant
from app.models.inventory import Inventory
from app.core.database import AsyncSessionLocal
from sqlalchemy import select, delete
from sqlalchemy.orm import selectinload
import uuid


class CartService:
    def __init__(self, session: AsyncSessionLocal):
        self.session = session

    async def get_or_create_cart(self, user_id: uuid.UUID, store_id: uuid.UUID | None = None):
        result = await self.session.execute(select(Cart).where(Cart.user_id == user_id))
        cart = result.scalar_one_or_none()
        if not cart:
            cart = Cart(user_id=user_id, store_id=store_id)
            self.session.add(cart)
            await self.session.flush()
            await self.session.refresh(cart)
        return cart

    async def add_item(self, user_id: uuid.UUID, variant_id: uuid.UUID, quantity: int, store_id: uuid.UUID):
        cart = await self.get_or_create_cart(user_id, store_id)
        cart.store_id = store_id
        await self.session.flush()
        inv_result = await self.session.execute(select(Inventory).where(
            Inventory.store_id == store_id, Inventory.variant_id == variant_id))
        inv = inv_result.scalar_one_or_none()
        available = inv.available if inv else 0
        ci_result = await self.session.execute(select(CartItem).where(
            CartItem.cart_id == cart.id, CartItem.variant_id == variant_id))
        ci = ci_result.scalar_one_or_none()
        total_wanted = quantity + (ci.quantity if ci else 0)
        if total_wanted > available:
            raise ValueError(f"Недостаточно товара. Доступно: {available}")
        var_result = await self.session.execute(select(ProductVariant).where(ProductVariant.id == variant_id))
        variant = var_result.scalar_one()
        if ci:
            ci.quantity = total_wanted
        else:
            ci = CartItem(cart_id=cart.id, variant_id=variant_id, quantity=quantity, price_at_add=variant.price)
            self.session.add(ci)
        await self.session.flush()
        await self.session.refresh(cart)
        return cart

    async def set_quantity(self, user_id: uuid.UUID, variant_id: uuid.UUID, quantity: int, store_id: uuid.UUID):
        cart = await self.get_or_create_cart(user_id, store_id)
        inv_result = await self.session.execute(select(Inventory).where(
            Inventory.store_id == store_id, Inventory.variant_id == variant_id))
        inv = inv_result.scalar_one_or_none()
        available = inv.available if inv else 0
        if quantity > available:
            raise ValueError(f"Недостаточно товара. Доступно: {available}")
        ci_result = await self.session.execute(select(CartItem).where(
            CartItem.cart_id == cart.id, CartItem.variant_id == variant_id))
        ci = ci_result.scalar_one_or_none()
        if not ci:
            raise ValueError("Товар не в корзине")
        if quantity <= 0:
            await self.session.delete(ci)
        else:
            ci.quantity = quantity
            await self.session.flush()
        await self.session.refresh(cart)
        return cart

    async def remove_item(self, user_id: uuid.UUID, variant_id: uuid.UUID):
        result = await self.session.execute(select(Cart).where(Cart.user_id == user_id))
        cart = result.scalar_one_or_none()
        if not cart:
            return
        ci_result = await self.session.execute(select(CartItem).where(
            CartItem.cart_id == cart.id, CartItem.variant_id == variant_id))
        ci = ci_result.scalar_one_or_none()
        if ci:
            await self.session.delete(ci)
            await self.session.flush()

    async def clear(self, user_id: uuid.UUID):
        result = await self.session.execute(select(Cart).where(Cart.user_id == user_id))
        cart = result.scalar_one_or_none()
        if cart:
            await self.session.execute(delete(CartItem).where(CartItem.cart_id == cart.id))
            await self.session.delete(cart)
            await self.session.flush()

    async def get_cart(self, user_id: uuid.UUID):
        result = await self.session.execute(
            select(Cart).where(Cart.user_id == user_id).options(selectinload(Cart.items))
        )
        cart = result.scalar_one_or_none()
        if not cart:
            return None
        return cart
