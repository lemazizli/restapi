"""Application entry point: app setup, lifespan, logging middleware, and routers."""

import logging
import time
from collections.abc import AsyncIterator, Awaitable, Callable
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, Response

from database import DB_PATH, init_db
from routers.records import router as records_router

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger: logging.Logger = logging.getLogger("finance_api")


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    """Run startup logic before the app serves requests, and shutdown logic after."""
    await init_db()
    logger.info("Database ready at %s", DB_PATH)
    yield
    logger.info("Application shutting down")


app: FastAPI = FastAPI(
    title="Finance Records API",
    description="A small FastAPI + SQLite (aiosqlite, no ORM) API for income and expense records.",
    version="1.0.0",
    lifespan=lifespan,
)


@app.middleware("http")
async def log_requests(
    request: Request,
    call_next: Callable[[Request], Awaitable[Response]],
) -> Response:
    """Log method, path, status code, and execution time (ms) for every request."""
    start_time: float = time.perf_counter()
    try:
        response: Response = await call_next(request)
    except Exception:
        elapsed_ms: float = (time.perf_counter() - start_time) * 1000
        logger.exception(
            "%s %s -> 500 (%.2f ms) unhandled error",
            request.method,
            request.url.path,
            elapsed_ms,
        )
        raise

    elapsed_ms = (time.perf_counter() - start_time) * 1000
    logger.info(
        "%s %s -> %d (%.2f ms)",
        request.method,
        request.url.path,
        response.status_code,
        elapsed_ms,
    )
    return response


app.include_router(records_router)
