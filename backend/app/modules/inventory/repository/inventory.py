import datetime
from typing import Any
from uuid import UUID

from sqlalchemy import and_, func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.catalogue.models.product import Product
from app.modules.catalogue.models.variant import Variant
from app.modules.inventory.models.inventory import Inventory
from app.modules.inventory.models.inventory_movement import InventoryMovement
from app.modules.inventory.models.reservation import Reservation


class InventoryRepository:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def lock_variant(self, variant_id: UUID) -> Variant | None:
        result = await self.db.execute(
            select(Variant).where(Variant.variant_id == variant_id).with_for_update()
        )

        return result.scalar_one_or_none()

    async def get_inventory_by_variant_id(self, variant_id: UUID) -> Inventory | None:
        result = await self.db.execute(
            select(Inventory).where(Inventory.variant_id == variant_id)
        )
        return result.scalar_one_or_none()

    async def create_inventory(self, variant_id: UUID, stock_on_hand: int) -> Inventory:

        new_inventory = Inventory(
            variant_id=variant_id, stock_on_hand=stock_on_hand, stock_reserved=0
        )
        self.db.add(new_inventory)
        await self.db.flush()
        return new_inventory

    async def set_stock_on_hand(
        self, inventory: Inventory, new_stock_on_hand: int
    ) -> Inventory:
        inventory.stock_on_hand = new_stock_on_hand
        await self.db.flush()
        return inventory

    async def create_inventory_movement(
        self, variant_id: UUID, quantity_delta: int, reason: str
    ) -> InventoryMovement:
        new_inventory_movement = InventoryMovement(
            variant_id=variant_id, quantity_delta=quantity_delta, reason=reason
        )
        self.db.add(new_inventory_movement)
        await self.db.flush()
        return new_inventory_movement

    async def list_inventory(
        self, page: int, page_size: int, search: str | None = None
    ) -> tuple[list[dict[str, Any], int]]:

        statement = (
            select(
                Product.name.label("product_name"),
                Variant.variant_id,
                Variant.sku,
                func.coalesce(Inventory.stock_on_hand, 0).label("stock_on_hand"),
                func.coalesce(Inventory.stock_reserved, 0).label("stock_reserved"),
            )
            .select_from(Variant)
            .join(Product, Product.product_id == Variant.product_id)
            .outerjoin(Inventory, Inventory.variant_id == Variant.variant_id)
        )

        count_statement = (
            select(func.count(Variant.variant_id))
            .select_from(Variant)
            .join(Product, Product.product_id == Variant.product_id)
        )

        search_term = search.strip() if search else ""

        if search_term:
            condition = or_(
                Product.name.ilike(f"%{search_term}%"),
                Variant.sku.ilike(f"%{search_term}%"),
            )
            statement = statement.where(condition)
            count_statement = count_statement.where(condition)

        total = (await self.db.execute(count_statement)).scalar_one()

        statement = (
            statement.order_by(Product.name, Variant.sku, Variant.variant_id)
            .offset((page - 1) * page_size)
            .limit(page_size)
        )

        result = await self.db.execute(statement)

        return [dict(row) for row in result.mappings().all()], total

    async def get_variant_by_id(self, variant_id: UUID) -> Variant | None:
        return await self.db.get(Variant, variant_id)

    async def get_inventory_for_update(self, variant_id: UUID) -> Inventory | None:
        result = await self.db.execute(
            select(Inventory)
            .where(Inventory.variant_id == variant_id)
            .with_for_update()
        )
        return result.scalar_one_or_none()

    async def create_reservation(
        self,
        *,
        variant_id: UUID,
        user_id: UUID,
        quantity: int,
        expires_at: datetime,
    ) -> Reservation:
        new_reservation = Reservation(
            variant_id=variant_id,
            user_id=user_id,
            quantity=quantity,
            expires_at=expires_at,
            status="active",
        )
        self.db.add(new_reservation)
        await self.db.flush()
        return new_reservation

    async def get_reservation_by_id(
        self, reservation_id: UUID, user_id: UUID
    ) -> Reservation | None:
        result = await self.db.execute(
            select(Reservation).where(
                Reservation.reservation_id == reservation_id,
                Reservation.user_id == user_id,
            )
        )
        return result.scalar_one_or_none()

    async def get_reservation_for_update(
        self, reservation_id: UUID, user_id: UUID
    ) -> Reservation | None:
        result = await self.db.execute(
            select(Reservation)
            .where(
                Reservation.reservation_id == reservation_id,
                Reservation.user_id == user_id,
            )
            .with_for_update()
            .execution_options(populate_existing=True)
        )
        return result.scalar_one_or_none()

    async def list_due_reservation_ids(self, now: datetime, limit: int) -> list[UUID]:

        result = await self.db.scalars(
            select(Reservation.reservation_id)
            .where(Reservation.status == "active", Reservation.expires_at <= now)
            .order_by(Reservation.expires_at)
            .limit(limit)
        )
        return list(result)

    async def get_reservation_by_reservation_id(
        self, reservation_id: UUID
    ) -> Reservation | None:
        return await self.db.get(Reservation, reservation_id)

    async def get_reservation_for_update_by_id(
        self, reservation_id: UUID
    ) -> Reservation | None:
        result = await self.db.execute(
            select(Reservation)
            .where(Reservation.reservation_id == reservation_id)
            .with_for_update()
            .execution_options(populate_existing=True)
        )
        return result.scalar_one_or_none()

    async def get_stock_counts(self, threshold: int = 5) -> tuple[int, int]:

        available = func.coalesce(Inventory.stock_on_hand, 0) - func.coalesce(
            Inventory.stock_reserved, 0
        )

        statement = (
            select(
                func.count().filter(available == 0),
                func.count().filter(and_(available > 0, available <= threshold)),
            )
            .select_from(Variant)
            .join(Product, Product.product_id == Variant.product_id)
            .outerjoin(Inventory, Inventory.variant_id == Variant.variant_id)
            .where(Variant.is_active.is_(True), Product.is_active.is_(True))
        )

        out_count, low_count = (await self.db.execute(statement)).one()
        return int(out_count), int(low_count)
