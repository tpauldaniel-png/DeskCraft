from typing import Annotated

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.modules.auth.dependencies import require_admin
from app.modules.inventory.schemas.inventory import (
    InventoryListResponse,
    StockAdjustmentRequest,
    StockAdjustmentResult,
    StockSummaryResponse,
)
from app.modules.inventory.service.inventory import InventoryService

router = APIRouter(prefix="/api/v1/inventory", tags=["Inventory"])


@router.post(
    "/adjust-stock",
    status_code=status.HTTP_200_OK,
    response_model=StockAdjustmentResult,
)
async def adjust_stock(
    stock_adjustment_request: StockAdjustmentRequest,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(require_admin),
) -> StockAdjustmentResult:
    inventory_service = InventoryService(db)
    result = await inventory_service.adjust_stock(
        variant_id=stock_adjustment_request.variant_id,
        quantity_delta=stock_adjustment_request.quantity_delta,
        reason=stock_adjustment_request.reason,
    )
    return result


@router.get(
    "/",
    status_code=status.HTTP_200_OK,
    response_model=InventoryListResponse,
)
async def list_inventory(
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user=Depends(require_admin),
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 20,
    search: Annotated[str | None, Query(max_length=200)] = None,
) -> InventoryListResponse:
    inventory_service = InventoryService(db)
    result = await inventory_service.list_inventory(
        page=page, page_size=page_size, search=search
    )
    return result


@router.get(
    "/stock-summary",
    response_model=StockSummaryResponse,
)
async def get_stock_summary(
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user=Depends(require_admin),
    threshold: Annotated[int, Query(ge=1, le=100)] = 5,
) -> StockSummaryResponse:
    inventory_service = InventoryService(db)
    result = await inventory_service.get_stock_summary(threshold=threshold)
    return result
