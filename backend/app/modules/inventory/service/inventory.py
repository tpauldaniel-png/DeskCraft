from uuid import UUID

from fastapi import status
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import AppException
from app.modules.inventory.repository.inventory import InventoryRepository
from app.modules.inventory.schemas.inventory import (
    InventoryAvailabilityResponse,
    InventoryListResponse,
    InventoryResponse,
    StockAdjustmentResult,
)


class InventoryService:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db
        self.inventory_repository = InventoryRepository(db)

    async def adjust_stock(
        self, variant_id: UUID, quantity_delta: int, reason: str
    ) -> StockAdjustmentResult:

        reason = reason.strip()

        if quantity_delta == 0:
            raise AppException(
                status_code=400,
                code="INVALID_QUANTITY_DELTA",
                message="Quantity delta must be non-zero.",
            )

        if not reason:
            raise AppException(
                status_code=400,
                code="INVALID_REASON",
                message="Reason must be a non-empty string.",
            )

        try:
            # Lock the variant to prevent concurrent modifications
            variant = await self.inventory_repository.lock_variant(variant_id)
            if not variant:
                raise AppException(
                    status_code=404,
                    code="VARIANT_NOT_FOUND",
                    message=f"Variant with ID {variant_id} not found.",
                )

            # Get the current inventory for the variant or create a new inventory record if it doesn't exist
            inventory = await self.inventory_repository.get_inventory_by_variant_id(
                variant_id
            )
            if not inventory:
                if quantity_delta < 0:
                    raise AppException(
                        status_code=409,
                        code="INSUFFICIENT_STOCK",
                        message="Cannot reduce stock for a variant that has no inventory.",
                    )

                inventory = await self.inventory_repository.create_inventory(
                    variant_id=variant_id, stock_on_hand=quantity_delta
                )

            else:
                # Update the stock_on_hand based on the quantity_delta
                new_stock_on_hand = inventory.stock_on_hand + quantity_delta

                if new_stock_on_hand < inventory.stock_reserved:
                    raise AppException(
                        status_code=409,
                        code="INSUFFICIENT_STOCK",
                        message="Adjustment would reduce stock below reserved stock.",
                    )

                await self.inventory_repository.set_stock_on_hand(
                    inventory=inventory, new_stock_on_hand=new_stock_on_hand
                )

            # Create an inventory movement record
            inventory_movement = (
                await self.inventory_repository.create_inventory_movement(
                    variant_id=variant_id, quantity_delta=quantity_delta, reason=reason
                )
            )

            # Prepare the result to return
            result = StockAdjustmentResult(
                variant_id=variant_id,
                stock_on_hand=inventory.stock_on_hand,
                stock_reserved=inventory.stock_reserved,
                available_stock=inventory.stock_on_hand - inventory.stock_reserved,
                quantity_delta=quantity_delta,
                inventory_movement_id=inventory_movement.inventory_movement_id,
            )

            await self.db.commit()
            return result

        except IntegrityError as e:
            await self.db.rollback()
            raise AppException(
                status_code=400,
                code="INTEGRITY_ERROR",
                message=f"Database integrity error: {str(e)}",
            )

        except SQLAlchemyError as e:
            await self.db.rollback()
            raise AppException(
                status_code=500,
                code="DATABASE_ERROR",
                message=f"Database error: {str(e)}",
            )

        except Exception:
            await self.db.rollback()
            raise

    async def list_inventory(
        self, page: int, page_size: int, search: str | None = None
    ) -> InventoryListResponse:

        rows, total = await self.inventory_repository.list_inventory(
            page=page, page_size=page_size, search=search
        )

        items = [
            InventoryResponse(
                **row,
                available_stock=row["stock_on_hand"] - row["stock_reserved"],
            )
            for row in rows
        ]

        return InventoryListResponse(
            items=items,
            total=total,
            page=page,
            page_size=page_size,
        )

    async def get_availability(self, variant_id: UUID) -> InventoryAvailabilityResponse:

        variant = await self.inventory_repository.get_variant_by_id(variant_id)
        if not variant:
            raise AppException(
                status_code=status.HTTP_404_NOT_FOUND,
                code="VARIANT_NOT_FOUND",
                message=f"Variant with ID {variant_id} not found.",
            )

        inventory = await self.inventory_repository.get_inventory_by_variant_id(
            variant_id
        )

        if not inventory:
            return InventoryAvailabilityResponse(
                variant_id=variant_id,
                stock_on_hand=0,
                stock_reserved=0,
                available_stock=0,
            )

        return InventoryAvailabilityResponse(
            variant_id=variant_id,
            stock_on_hand=inventory.stock_on_hand,
            stock_reserved=inventory.stock_reserved,
            available_stock=inventory.stock_on_hand - inventory.stock_reserved,
        )

    async def ensure_available(
        self, variant_id: UUID, requested_quantity: int
    ) -> InventoryAvailabilityResponse:

        if requested_quantity < 1:
            raise AppException(
                status_code=status.HTTP_400_BAD_REQUEST,
                code="INVALID_REQUESTED_QUANTITY",
                message="Requested quantity must be greater than zero.",
            )

        availability = await self.get_availability(variant_id)

        if requested_quantity > availability.available_stock:
            raise AppException(
                status_code=status.HTTP_409_CONFLICT,
                code="INSUFFICIENT_STOCK",
                message=f"Requested quantity {requested_quantity} exceeds available stock {availability.available_stock}.",
            )

        return availability
