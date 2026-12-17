from typing import Annotated
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, StringConstraints

reason = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=1, max_length=500)
]


class StockAdjustmentResult(BaseModel):
    variant_id: UUID
    stock_on_hand: int = Field(..., ge=0)
    stock_reserved: int = Field(..., ge=0)
    available_stock: int = Field(..., ge=0)
    quantity_delta: int
    inventory_movement_id: UUID


class StockAdjustmentRequest(BaseModel):
    variant_id: UUID
    quantity_delta: int
    reason: reason


class InventoryResponse(BaseModel):
    product_name: str
    variant_id: UUID
    sku: str
    stock_on_hand: int = Field(ge=0)
    stock_reserved: int = Field(ge=0)
    available_stock: int = Field(ge=0)


class InventoryListResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    items: list[InventoryResponse]
    total: int
    page: int
    page_size: int


class InventoryAvailabilityResponse(BaseModel):
    variant_id: UUID
    stock_on_hand: int = Field(ge=0)
    stock_reserved: int = Field(ge=0)
    available_stock: int = Field(ge=0)


class StockSummaryResponse(BaseModel):
    out_of_stock: int
    low_stock: int
    threshold: int
