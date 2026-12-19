from decimal import Decimal
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class DeliveryOptionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    delivery_option_id: UUID
    name: str
    description: str
    price: Decimal
