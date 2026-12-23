from decimal import Decimal
from uuid import UUID

from fastapi import status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import AppException
from app.modules.cart.service.cart import CartService
from app.modules.checkout.repositories.checkout import CheckoutRepository
from app.modules.checkout.schemas.checkout import (
    CheckoutPreviewRequest,
    CheckoutPreviewResponse,
    CheckoutValidateRequest,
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

    async def validate_checkout(
        self,
        user_id: UUID,
        data: CheckoutValidateRequest,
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

        delivery_charge = await self.checkout_repository.get_active_delivery_option(
            delivery_option_id=data.delivery_option_id
        )

        if delivery_charge is None:
            raise AppException(
                status_code=status.HTTP_404_NOT_FOUND,
                code="DELIVERY_OPTION_NOT_FOUND",
                message="The provided delivery option is not active or does not exist.",
            )

        items = await self.checkout_repository.list_checkout_items(user_id=user_id)

        if not items:
            raise AppException(
                status_code=status.HTTP_400_BAD_REQUEST,
                code="CART_EMPTY",
                message="The cart is empty.",
            )

        subtotal = Decimal("0.00")

        for item in items:
            if not (
                item["variant_active"]
                and item["product_active"]
                and item["category_active"]
            ):
                raise AppException(
                    status_code=status.HTTP_409_CONFLICT,
                    code="ITEM_UNAVAILABLE",
                    message=f"Item with variant ID {item['variant_id']} is inactive.",
                )

            if item["quantity"] > item["available_stock"]:
                raise AppException(
                    status_code=status.HTTP_409_CONFLICT,
                    code="INSUFFICIENT_STOCK",
                    message=f"Insufficient stock for variant ID {item['variant_id']}. Requested: {item['quantity']}, Available: {item['available_stock']}.",
                )

            subtotal += item["unit_price"] * item["quantity"]

        total = subtotal + delivery_charge

        expected_items = {item.variant_id: item for item in data.expected_items}

        if len(expected_items) != len(data.expected_items):
            raise AppException(
                status_code=status.HTTP_400_BAD_REQUEST,
                code="DUPLICATE_VARIANTS",
                message="Duplicate variant IDs found in expected items.",
            )

        expected_quantities = {
            item.variant_id: item.quantity for item in data.expected_items
        }

        current_quantities = {item["variant_id"]: item["quantity"] for item in items}

        if expected_quantities != current_quantities:
            raise AppException(
                status_code=status.HTTP_409_CONFLICT,
                code="QUANTITY_MISMATCH",
                message="The quantities of items in the cart do not match the expected quantities.",
            )

        price_changed = any(
            expected_items[item["variant_id"]].unit_price != item["unit_price"]
            for item in items
        )

        result = CheckoutPreviewResponse(
            subtotal=subtotal,
            delivery_charge=delivery_charge,
            total=total,
        )

        if price_changed or total != data.expected_total:
            raise AppException(
                status_code=status.HTTP_409_CONFLICT,
                code="PRICE_MISMATCH",
                message="The total price or unit prices of items in the cart do not match the expected values.",
                details=result.dict(),
            )

        return result
