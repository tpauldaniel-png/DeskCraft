from decimal import Decimal
from uuid import UUID

from sqlalchemy import RowMapping, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.addresses.models.address import Address
from app.modules.cart.models.cart import Cart, CartItem
from app.modules.catalogue.models.category import Category
from app.modules.catalogue.models.product import Product
from app.modules.catalogue.models.variant import Variant
from app.modules.delivery_options.models.delivery_option import DeliveryOption
from app.modules.inventory.models.inventory import Inventory


class CheckoutRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def address_belongs_to_user(self, address_id: UUID, user_id: UUID) -> bool:
        query = select(Address.address_id).where(
            Address.address_id == address_id, Address.user_id == user_id
        )

        return await self.db.scalar(query) is not None

    async def get_active_delivery_option(
        self, delivery_option_id: UUID
    ) -> Decimal | None:
        query = select(DeliveryOption.price).where(
            DeliveryOption.delivery_option_id == delivery_option_id,
            DeliveryOption.is_active.is_(True),
        )

        return await self.db.scalar(query)

    async def list_checkout_items(
        self,
        user_id: UUID,
    ) -> list[RowMapping]:

        query = (
            select(
                CartItem.variant_id,
                CartItem.quantity,
                Variant.sku,
                Variant.price.label("unit_price"),
                Variant.is_active.label("variant_is_active"),
                Product.name.label("product_name"),
                Product.is_active.label("product_is_active"),
                Category.is_active.label("category_is_active"),
                func.coalesce(
                    Inventory.stock_on_hand - Inventory.stock_reserved, 0
                ).label("available_stock"),
            )
            .select_from(CartItem)
            .join(Cart, CartItem.cart_id == Cart.cart_id)
            .outerjoin(Variant, CartItem.variant_id == Variant.variant_id)
            .outerjoin(Product, Variant.product_id == Product.product_id)
            .outerjoin(Category, Product.category_id == Category.category_id)
            .outerjoin(Inventory, Variant.variant_id == Inventory.variant_id)
            .where(Cart.user_id == user_id)
            .order_by(CartItem.variant_id)
        )

        result = await self.db.execute(query)
        return list(result.mappings().all())
