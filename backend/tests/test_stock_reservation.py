import asyncio
from collections.abc import AsyncIterator, Awaitable, Callable
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from decimal import Decimal
from uuid import UUID, uuid4

import pytest
from sqlalchemy import delete, select, update
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, async_sessionmaker

from app.core.exceptions import AppException
from app.modules.catalogue.models.category import Category
from app.modules.catalogue.models.product import Product
from app.modules.catalogue.models.variant import Variant
from app.modules.inventory.models.inventory import Inventory
from app.modules.inventory.models.inventory_movement import InventoryMovement
from app.modules.inventory.models.reservation import Reservation
from app.modules.inventory.service.inventory import InventoryService
from app.modules.users.models.users import User

pytestmark = pytest.mark.anyio


@dataclass(frozen=True)
class StockCase:
    sessions: async_sessionmaker[AsyncSession]
    user_id: UUID
    variant_id: UUID
    product_id: UUID
    category_id: UUID


@dataclass(frozen=True)
class StockSnapshot:
    on_hand: int
    reserved: int
    reservations: dict[UUID, tuple[str, int]]
    movements: list[int]


@pytest.fixture
async def stock_case(test_engine: AsyncEngine) -> AsyncIterator[StockCase]:
    sessions = async_sessionmaker(test_engine, expire_on_commit=False)
    suffix = uuid4().hex

    async with sessions() as db:
        user = User(
            first_name="Test",
            last_name="User",
            email=f"reservation-{suffix}@example.com",
            password_hash="unused",
        )

        category = Category(
            name=f"Concurrency {suffix}",
            is_active=True,
        )

        db.add_all([user, category])
        await db.flush()

        product = Product(
            category_id=category.category_id,
            name="Test Product",
            slug=f"test-product-{suffix}",
            is_active=True,
        )

        db.add(product)
        await db.flush()

        variant = Variant(
            product_id=product.product_id,
            name="Test Variant",
            sku=f"test-variant-{suffix}",
            price=Decimal("100.00"),
            is_active=True,
        )

        db.add(variant)
        await db.flush()

        db.add(
            Inventory(
                variant_id=variant.variant_id,
                stock_on_hand=5,
                stock_reserved=0,
            )
        )

        await db.commit()

        case = StockCase(
            sessions=sessions,
            user_id=user.user_id,
            variant_id=variant.variant_id,
            product_id=product.product_id,
            category_id=category.category_id,
        )

    try:
        yield case

    finally:
        async with sessions() as db:
            await db.execute(
                delete(Reservation).where(Reservation.user_id == case.user_id)
            )
            await db.execute(
                delete(InventoryMovement).where(
                    InventoryMovement.variant_id == case.variant_id
                )
            )
            await db.execute(
                delete(Inventory).where(Inventory.variant_id == case.variant_id)
            )
            await db.execute(
                delete(Variant).where(Variant.variant_id == case.variant_id)
            )
            await db.execute(
                delete(Product).where(Product.product_id == case.product_id)
            )
            await db.execute(
                delete(Category).where(Category.category_id == case.category_id)
            )
            await db.execute(delete(User).where(User.user_id == case.user_id))
            await db.commit()


async def snapshot(case: StockCase) -> StockSnapshot:
    async with case.sessions() as db:
        inventory = (
            await db.scalars(
                select(Inventory).where(Inventory.variant_id == case.variant_id)
            )
        ).one()
        reservations = (
            await db.scalars(
                select(Reservation).where(Reservation.variant_id == case.variant_id)
            )
        ).all()
        movements = (
            await db.scalars(
                select(InventoryMovement.quantity_delta)
                .where(InventoryMovement.variant_id == case.variant_id)
                .order_by(InventoryMovement.created_at.asc())
            )
        ).all()

        return StockSnapshot(
            on_hand=inventory.stock_on_hand,
            reserved=inventory.stock_reserved,
            reservations={
                res.reservation_id: (res.status, res.quantity) for res in reservations
            },
            movements=list(movements),
        )


async def race_pair(
    first: Callable[[], Awaitable[object]],
    second: Callable[[], Awaitable[object]],
) -> tuple[object, object]:

    read_count = 0
    start = asyncio.Event()

    async def participant(work: Callable[[], Awaitable[object]]) -> object:
        nonlocal read_count

        read_count += 1
        if read_count == 2:
            start.set()

        await start.wait()
        return await work()

    results = await asyncio.gather(
        participant(first), participant(second), return_exceptions=True
    )

    for result in results:
        if isinstance(result, Exception):
            raise result

    return results[0], results[1]


async def try_reserve(case: StockCase, quantity: int) -> str:
    async with case.sessions() as db:
        try:
            await InventoryService(db).reserve_stock(
                variant_id=case.variant_id, user_id=case.user_id, quantity=quantity
            )

            return "reserved"

        except AppException as e:
            if e.code != "INSUFFICIENT_STOCK":
                raise

            return "rejected"


async def try_decrease_stock(case: StockCase) -> str:
    async with case.sessions() as db:
        try:
            await InventoryService(db).adjust_stock(
                variant_id=case.variant_id, quantity_delta=-3, reason="Concurrency Test"
            )

            return "decreased"

        except AppException as e:
            if e.code != "INSUFFICIENT_STOCK":
                raise

            return "rejected"


async def create_reservations(case: StockCase, quantity: int) -> UUID:
    async with case.sessions() as db:
        reservation = await InventoryService(db).reserve_stock(
            variant_id=case.variant_id, user_id=case.user_id, quantity=quantity
        )

        return reservation.reservation_id


async def make_overdue(case: StockCase, reservation_id: UUID) -> None:
    async with case.sessions() as db:
        await db.execute(
            update(Reservation)
            .where(Reservation.reservation_id == reservation_id)
            .values(expires_at=datetime.now(UTC) - timedelta(minutes=1))
        )
        await db.commit()


async def test_two_reservations_cannot_oversell(stock_case: StockCase) -> None:

    outcomes = await race_pair(
        lambda: try_reserve(stock_case, 3), lambda: try_reserve(stock_case, 3)
    )

    assert set(outcomes) == {"reserved", "rejected"}

    state = await snapshot(stock_case)

    assert (state.on_hand, state.reserved) == (5, 3)
    assert state.on_hand - state.reserved == 2
    assert list(state.reservations.values()) == [("active", 3)]
    assert state.movements == []


async def test_reservation_racing_with_stock_decrease(stock_case: StockCase) -> None:

    outcomes = await race_pair(
        lambda: try_reserve(stock_case, 3), lambda: try_decrease_stock(stock_case)
    )

    assert outcomes.count("rejected") == 1

    state = await snapshot(stock_case)
    assert 0 <= state.reserved <= state.on_hand

    if "reserved" in outcomes:
        assert "decreased" not in outcomes
        assert state.reserved == 3
        assert state.on_hand == 2
        assert list(state.reservations.values()) == [("active", 3)]
        assert state.movements == []

    else:
        assert "decreased" in outcomes
        assert state.reserved == 0
        assert state.on_hand == 2
        assert state.reservations == {}
        assert state.movements == [-3]


async def test_two_releases_only_return_stock_once(stock_case: StockCase) -> None:

    reservation_id = await create_reservations(stock_case, 3)

    async def release() -> str:
        async with stock_case.sessions() as db:
            reservation = await InventoryService(db).release_reservation(
                reservation_id=reservation_id, user_id=stock_case.user_id
            )

            return reservation.status

    outcomes = await race_pair(release, release)

    assert outcomes == ("released", "released")

    state = await snapshot(stock_case)
    assert (state.on_hand, state.reserved) == (5, 0)
    assert state.reservations == {reservation_id: ("released", 3)}


async def test_release_racing_with_expiry_only_returns_stock_once(
    stock_case: StockCase,
) -> None:

    reservation_id = await create_reservations(stock_case, 3)
    await make_overdue(stock_case, reservation_id)

    async def release() -> str:
        async with stock_case.sessions() as db:
            reservation = await InventoryService(db).release_reservation(
                reservation_id=reservation_id, user_id=stock_case.user_id
            )

            return reservation.status

    async def expire() -> str:
        async with stock_case.sessions() as db:
            return await InventoryService(db).expire_reservation(reservation_id)

    released_status, expired_status = await race_pair(release, expire)

    assert (released_status, expired_status) in {("released", False), ("expired", True)}

    state = await snapshot(stock_case)

    assert (state.on_hand, state.reserved) == (5, 0)
    assert len(state.reservations) == 1
    assert state.reservations[reservation_id][0] in {"released", "expired"}


async def test_expired_batch_repeatable(stock_case: StockCase) -> None:

    overdue_id = await create_reservations(stock_case, 3)
    future_id = await create_reservations(stock_case, 1)

    await make_overdue(stock_case, overdue_id)

    async with stock_case.sessions() as db:
        first_count = await InventoryService(db).expire_due_reservations()

    async with stock_case.sessions() as db:
        second_count = await InventoryService(db).expire_due_reservations()

    assert first_count == 1
    assert second_count == 0

    state = await snapshot(stock_case)
    assert (state.on_hand, state.reserved) == (5, 1)
    assert state.reservations[overdue_id] == ("expired", 3)
    assert state.reservations[future_id] == ("active", 1)


async def test_failed_reservation_does_not_change_stock(stock_case: StockCase) -> None:

    async with stock_case.sessions() as db:
        with pytest.raises(AppException) as exc_info:
            await InventoryService(db).reserve_stock(
                variant_id=stock_case.variant_id, user_id=stock_case.user_id, quantity=6
            )

    assert exc_info.value.code == "INSUFFICIENT_STOCK"

    state = await snapshot(stock_case)
    assert (state.on_hand, state.reserved) == (5, 0)
    assert state.reservations == {}
    assert state.movements == []
