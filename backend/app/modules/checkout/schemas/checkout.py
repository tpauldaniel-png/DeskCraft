from decimal import Decimal
from uuid import UUID

from pydantic import BaseModel, Field


class CheckoutPreviewRequest(BaseModel):
    address_id: UUID
    delivery_option_id: UUID


class CheckoutPreviewResponse(BaseModel):
    subtotal: Decimal = Field(ge=0)
    delivery_charge: Decimal = Field(ge=0)
    total: Decimal = Field(ge=0)


class CheckoutExpectedItem(BaseModel):
    variant_id: UUID
    quantity: int = Field(gt=0, strict=True)
    unit_price: Decimal = Field(ge=0)


class CheckoutValidateRequest(BaseModel):
    expected_items: list[CheckoutExpectedItem] = Field(min_length=1)
    expected_total: Decimal = Field(ge=0)
