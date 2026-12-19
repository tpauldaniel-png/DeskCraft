from decimal import Decimal
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import AppException
from app.modules.delivery_options.models.delivery_option import DeliveryOption
from app.modules.delivery_options.repository.delivery_option import (
    DeliveryOptionRepository,
)


class DeliveryOptionService:
    def __init__(self, db: AsyncSession):
        self.repository = DeliveryOptionRepository(db)

    async def list_active_delivery_options(self) -> list[DeliveryOption]:
        return await self.repository.list_active()

    async def calculate_delivery_charge(
        self,
        delivery_option_id: UUID,
    ) -> Decimal:

        option = await self.repository.get_active_by_id(delivery_option_id)

        if option is None:
            raise AppException(
                status_code=404,
                code="DELIVERY_OPTION_NOT_FOUND",
                message=f"Delivery option with ID {delivery_option_id} not found or is inactive.",
            )

        return option.price

    async def calculate_total(
        self,
        delivery_option_id: UUID,
        cart_subtotal: Decimal,
    ) -> Decimal:

        if cart_subtotal < Decimal("0.00"):
            raise AppException(
                status_code=400,
                code="INVALID_CART_SUBTOTAL",
                message="Cart subtotal cannot be negative.",
            )

        delivery_charge = await self.calculate_delivery_charge(delivery_option_id)
        total = cart_subtotal + delivery_charge
        return total
