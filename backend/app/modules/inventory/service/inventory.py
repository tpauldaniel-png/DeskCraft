import datetime
from uuid import UUID

from fastapi import status
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import AppException
from app.modules.inventory.models.reservation import Reservation
from app.modules.inventory.repository.inventory import InventoryRepository
from app.modules.inventory.schemas.inventory import (
    InventoryAvailabilityResponse,
    InventoryListResponse,
    InventoryResponse,
    StockAdjustmentResult,
    StockSummaryResponse,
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

    async def reserve_stock(
        self,
        *,
        variant_id: UUID,
        user_id: UUID,
        quantity: int,
    ) -> Reservation:

        if quantity <= 0:
            raise AppException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                code="INVALID_QUANTITY",
                message="Quantity must be greater than zero.",
            )

        try:
            variant = await self.inventory_repository.lock_variant(variant_id)
            if not variant:
                raise AppException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    code="VARIANT_NOT_FOUND",
                    message=f"Variant with ID {variant_id} not found.",
                )

            inventory = await self.inventory_repository.get_inventory_for_update(
                variant_id
            )

            available = (
                (inventory.stock_on_hand - inventory.stock_reserved) if inventory else 0
            )

            if quantity > available:
                raise AppException(
                    status_code=status.HTTP_409_CONFLICT,
                    code="INSUFFICIENT_STOCK",
                    message=f"Requested quantity {quantity} exceeds available stock {available}.",
                )

            inventory.stock_reserved += quantity

            reservation = await self.inventory_repository.create_reservation(
                variant_id=variant_id,
                user_id=user_id,
                quantity=quantity,
                expires_at=datetime.datetime.now(datetime.UTC)
                + datetime.timedelta(minutes=15),
            )

            await self.db.commit()

        except IntegrityError as e:
            await self.db.rollback()
            raise AppException(
                status_code=status.HTTP_400_BAD_REQUEST,
                code="INTEGRITY_ERROR",
                message=f"Database integrity error: {str(e)}",
            )

        except SQLAlchemyError as e:
            await self.db.rollback()
            raise AppException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                code="DATABASE_ERROR",
                message=f"Database error: {str(e)}",
            )

        except Exception:
            await self.db.rollback()
            raise

        await self.db.refresh(reservation)
        return reservation

    async def release_reservation(
        self, *, reservation_id: UUID, user_id: UUID
    ) -> Reservation:

        try:
            preview = await self.inventory_repository.get_reservation_by_id(
                reservation_id, user_id
            )

            if not preview:
                raise AppException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    code="RESERVATION_NOT_FOUND",
                    message=f"Reservation with ID {reservation_id} not found for user {user_id}.",
                )

            await self.inventory_repository.lock_variant(preview.variant_id)

            inventory = await self.inventory_repository.get_inventory_for_update(
                preview.variant_id
            )

            reservation = await self.inventory_repository.get_reservation_for_update(
                reservation_id, user_id
            )

            if inventory is None or reservation is None:
                raise AppException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    code="RESERVATION_OR_INVENTORY_NOT_FOUND",
                    message=f"Reservation or inventory not found for reservation ID {reservation_id} and user ID {user_id}.",
                )

            if reservation.status == "active":
                if inventory.stock_reserved < reservation.quantity:
                    raise AppException(
                        status_code=status.HTTP_409_CONFLICT,
                        code="INSUFFICIENT_RESERVED_STOCK",
                        message=f"Reserved stock {inventory.stock_reserved} is less than the reservation quantity {reservation.quantity}.",
                    )

                inventory.stock_reserved -= reservation.quantity
                reservation.status = "released"
                reservation.closed_at = datetime.datetime.now(datetime.UTC)

            elif reservation.status == "confirmed":
                raise AppException(
                    status_code=status.HTTP_409_CONFLICT,
                    code="RESERVATION_ALREADY_CONFIRMED",
                    message=f"Reservation with ID {reservation_id} has already been confirmed and cannot be released.",
                )

            # Already released or expired reservations: leave the balance unchanged.

            await self.db.commit()

        except IntegrityError as e:
            await self.db.rollback()
            raise AppException(
                status_code=status.HTTP_400_BAD_REQUEST,
                code="INTEGRITY_ERROR",
                message=f"Database integrity error: {str(e)}",
            )

        except SQLAlchemyError as e:
            await self.db.rollback()
            raise AppException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                code="DATABASE_ERROR",
                message=f"Database error: {str(e)}",
            )

        except Exception:
            await self.db.rollback()
            raise

        await self.db.refresh(reservation)
        return reservation

    async def expire_reservation(self, reservation_id: UUID) -> bool:

        try:
            preview = await self.inventory_repository.get_reservation_by_reservation_id(
                reservation_id
            )

            if preview is None:
                await self.db.rollback()
                return False

            await self.inventory_repository.lock_variant(preview.variant_id)

            inventory = await self.inventory_repository.get_inventory_for_update(
                preview.variant_id
            )

            reservation = (
                await self.inventory_repository.get_reservation_for_update_by_id(
                    reservation_id
                )
            )

            now = datetime.datetime.now(datetime.UTC)

            if (
                reservation is None
                or reservation.status != "active"
                or reservation.expires_at > now
            ):
                await self.db.rollback()
                return False

            if inventory is None or inventory.stock_reserved < reservation.quantity:
                raise AppException(
                    status_code=status.HTTP_409_CONFLICT,
                    code="INSUFFICIENT_RESERVED_STOCK",
                    message=" Reserved stock is less than the reservation quantity.",
                )

            inventory.stock_reserved -= reservation.quantity
            reservation.status = "expired"
            reservation.closed_at = now

            await self.db.commit()
            return True

        except IntegrityError as e:
            await self.db.rollback()
            raise AppException(
                status_code=status.HTTP_400_BAD_REQUEST,
                code="INTEGRITY_ERROR",
                message=f"Database integrity error: {str(e)}",
            )

        except SQLAlchemyError as e:
            await self.db.rollback()
            raise AppException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                code="DATABASE_ERROR",
                message=f"Database error: {str(e)}",
            )

        except Exception:
            await self.db.rollback()
            raise

    async def expire_due_reservations(self, limit: int = 100) -> int:

        due_ids = await self.inventory_repository.list_due_reservation_ids(
            now=datetime.datetime.now(datetime.UTC), limit=limit
        )

        await self.db.rollback()

        expired_count = 0

        for reservation_id in due_ids:
            if await self.expire_reservation(reservation_id):
                expired_count += 1

        return expired_count

    async def get_stock_summary(self, threshold: int = 5) -> StockSummaryResponse:

        out_of_stock, low_stock = await self.inventory_repository.get_stock_counts(
            threshold=threshold
        )

        return StockSummaryResponse(
            out_of_stock=out_of_stock, low_stock=low_stock, threshold=threshold
        )
