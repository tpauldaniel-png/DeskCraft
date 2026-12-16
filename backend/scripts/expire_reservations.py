import asyncio

from app.db.session import get_db
from app.modules.inventory.service.inventory import InventoryRepository


async def main() -> None:
    async for db in get_db():
        count = await InventoryRepository(db).expire_due_reservations()
        print(f"Expired {count} reservations.")


if __name__ == "__main__":
    asyncio.run(main())
