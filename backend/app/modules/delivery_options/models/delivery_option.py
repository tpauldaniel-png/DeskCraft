from decimal import Decimal
from uuid import UUID

from sqlalchemy import CheckConstraint, Numeric, text
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.dialects.postgresql import VARCHAR
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class DeliveryOption(Base):
    __tablename__ = "delivery_options"

    delivery_option_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        primary_key=True,
        nullable=False,
        server_default=text("gen_random_uuid()"),
    )
    name: Mapped[str] = mapped_column(VARCHAR(100), nullable=False, unique=True)
    description: Mapped[str] = mapped_column(VARCHAR(255), nullable=False)
    price: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    is_active: Mapped[bool] = mapped_column(nullable=False, server_default=text("true"))

    __table_args__ = (
        CheckConstraint(price >= 0, name="check_delivery_option_price_non_negative"),
    )
