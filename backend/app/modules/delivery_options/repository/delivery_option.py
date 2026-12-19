from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.delivery_options.models.delivery_option import DeliveryOption


class DeliveryOptionRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def list_active(
        self,
    ) -> list[DeliveryOption]:

        statement = (
            select(DeliveryOption)
            .where(DeliveryOption.is_active.is_(True))
            .order_by(DeliveryOption.name)
        )
        result = await self.db.scalars(statement)
        return list(result.all())

    async def get_active_by_id(
        self,
        delivery_option_id: UUID,
    ) -> DeliveryOption | None:

        statement = select(DeliveryOption).where(
            DeliveryOption.delivery_option_id == delivery_option_id,
            DeliveryOption.is_active.is_(True),
        )
        result = await self.db.scalars(statement)
        return result.one_or_none()
