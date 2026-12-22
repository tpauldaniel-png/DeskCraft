from decimal import Decimal
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.addresses.models.address import Address
from app.modules.delivery_options.models.delivery_option import DeliveryOption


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
