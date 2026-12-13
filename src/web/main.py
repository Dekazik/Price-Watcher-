import asyncio
import sys
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from pathlib import Path

ROOT_DIR = str(Path(__file__).resolve().parents[2])
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from src.database.db import init_db
from src.web.routes import add_product, dashboard, product_detail, products, settings
from src.web.utils.helpers import check_due_products


async def _auto_check_loop() -> None:
    """Periodically trigger price checks for products whose interval elapsed."""
    await asyncio.sleep(5)
    while True:
        try:
            await asyncio.to_thread(check_due_products)
        except asyncio.CancelledError:
            raise
        except Exception as exc:
            print(f"Auto-check loop error: {exc}")
        await asyncio.sleep(30)


@asynccontextmanager
async def lifespan(_app: FastAPI) -> AsyncIterator[None]:
    init_db()
    task = asyncio.create_task(_auto_check_loop())
    try:
        yield
    finally:
        task.cancel()
        try:
            await task
        except asyncio.CancelledError:
            pass


app = FastAPI(lifespan=lifespan)

app.mount(
    "/static",
    StaticFiles(directory="src/web/static"),
    name="static"
)

app.include_router(dashboard.router)
app.include_router(products.router)
app.include_router(product_detail.router)
app.include_router(add_product.router)
app.include_router(settings.router)
