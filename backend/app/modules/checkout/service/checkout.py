from uuid import UUID

from fastapi import status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import AppException
from app.modules.cart.service.cart import CartService
from app.modules.checkout.repositories.checkout import CheckoutRepository
from app.modules.checkout.schemas.checkout import (
    CheckoutPreviewRequest,
    CheckoutPreviewResponse,
)


class CheckoutService:
    def __init__(self, db: AsyncSession):
        self.cart_service = CartService(db)
        self.checkout_repository = CheckoutRepository(db)

    async def preview_checkout(
        self,
        user_id: UUID,
        data: CheckoutPreviewRequest,
    ) -> CheckoutPreviewResponse:

        owns_address = await self.checkout_repository.address_belongs_to_user(
            address_id=data.address_id,
            user_id=user_id,
        )

        if not owns_address:
            raise AppException(
                status_code=status.HTTP_403_FORBIDDEN,
                code="ADDRESS_NOT_OWNED",
                message="The provided address does not belong to the user.",
            )

        cart = await self.cart_service.get_cart(user_id=user_id)

        if not cart.items:
            raise AppException(
                status_code=status.HTTP_400_BAD_REQUEST,
                code="CART_EMPTY",
                message="The cart is empty.",
            )

        delivery_charge = await self.checkout_repository.get_active_delivery_option(
            delivery_option_id=data.delivery_option_id
        )

        if delivery_charge is None:
            raise AppException(
                status_code=status.HTTP_404_NOT_FOUND,
                code="DELIVERY_OPTION_NOT_FOUND",
                message="The provided delivery option is not active or does not exist.",
            )

        sub_total = cart.cart_subtotal

        return CheckoutPreviewResponse(
            subtotal=sub_total,
            delivery_charge=delivery_charge,
            total=sub_total + delivery_charge,
        )
