from typing import Annotated

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.modules.auth.dependencies import get_current_user
from app.modules.checkout.schemas.checkout import (
    CheckoutExpectedItem,
    CheckoutPreviewRequest,
    CheckoutPreviewResponse,
    CheckoutValidateRequest,
)
from app.modules.checkout.service.checkout import CheckoutService
from app.modules.users.models.users import User

router = APIRouter(prefix="/api/v1/checkout", tags=["Checkout"])


@router.post(
    "/preview", response_model=CheckoutPreviewResponse, status_code=status.HTTP_200_OK
)
async def preview_checkout(
    request: CheckoutPreviewRequest,
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
):
    checkout_service = CheckoutService(db)
    checkout_preview = await checkout_service.preview_checkout(
        user_id=current_user.user_id,
        data=request,
    )
    return checkout_preview


@router.post(
    "/validate",
    response_model=list[CheckoutExpectedItem],
    status_code=status.HTTP_200_OK,
)
async def validate_checkout(
    request: CheckoutValidateRequest,
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
):
    checkout_service = CheckoutService(db)
    validation_result = await checkout_service.validate_checkout(
        user_id=current_user.user_id,
        data=request,
    )
    return validation_result
