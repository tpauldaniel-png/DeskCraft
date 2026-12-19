from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.modules.delivery_options.schemas.delivery_option import (
    DeliveryOptionResponse,
)
from app.modules.delivery_options.service.delivery_option import DeliveryOptionService

router = APIRouter(prefix="/api/v1/delivery-options", tags=["Delivery Options"])


@router.get("", response_model=list[DeliveryOptionResponse])
async def list_delivery_options(
    db: Annotated[AsyncSession, Depends(get_db)],
) -> list[DeliveryOptionResponse]:

    service = DeliveryOptionService(db)
    delivery_options = await service.list_active_delivery_options()

    return [
        DeliveryOptionResponse.model_validate(option) for option in delivery_options
    ]
