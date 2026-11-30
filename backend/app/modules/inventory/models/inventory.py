from datetime import datetime
from uuid import UUID

from sqlalchemy import TIMESTAMP, CheckConstraint, ForeignKey, text
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class Inventory(Base):
    __tablename__ = "inventory"

    inventory_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        primary_key=True,
        nullable=False,
        server_default=text("gen_random_uuid()"),
    )
    variant_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("variants.variant_id"),
        nullable=False,
        unique=True,
    )
    stock_on_hand: Mapped[int] = mapped_column(
        nullable=False,
        server_default=text("0"),
    )
    stock_reserved: Mapped[int] = mapped_column(
        nullable=False,
        server_default=text("0"),
    )
    created_at: Mapped[datetime] = mapped_column(
        TIMESTAMP(timezone=True),
        server_default=text("CURRENT_TIMESTAMP"),
        nullable=False,
    )

    updated_at: Mapped[datetime] = mapped_column(
        TIMESTAMP(timezone=True),
        server_default=text("CURRENT_TIMESTAMP"),
        nullable=False,
        onupdate=text("CURRENT_TIMESTAMP"),
    )

    __table_args__ = (
        CheckConstraint("stock_on_hand >= 0", name="check_stock_on_hand_non_negative"),
        CheckConstraint(
            "stock_reserved >= 0", name="check_stock_reserved_non_negative"
        ),
        CheckConstraint(
            "stock_reserved <= stock_on_hand",
            name="check_stock_reserved_not_exceeding_stock_on_hand",
        ),
    )
