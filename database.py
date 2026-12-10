"""SQLite connection handling and schema creation using aiosqlite (no ORM)."""

from collections.abc import AsyncIterator
from pathlib import Path

import aiosqlite

# Store finance.db next to this file so it always lands inside finance_api/.
DB_PATH: Path = Path(__file__).resolve().parent / "finance.db"

CREATE_RECORDS_TABLE_SQL: str = """
CREATE TABLE IF NOT EXISTS records (
    id       INTEGER PRIMARY KEY AUTOINCREMENT,
    title    TEXT    NOT NULL,
    amount   REAL    NOT NULL CHECK (amount > 0),
    type     TEXT    NOT NULL CHECK (type IN ('income', 'expense')),
    date     TEXT    NOT NULL,
    category TEXT    NOT NULL
)
"""


async def init_db() -> None:
    """Create finance.db and the records table if they do not already exist."""
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(CREATE_RECORDS_TABLE_SQL)
        await db.commit()


async def get_db() -> AsyncIterator[aiosqlite.Connection]:
    """FastAPI dependency: open one connection per request and always close it."""
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        yield db
