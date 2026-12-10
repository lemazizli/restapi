"""CRUD endpoints for financial records, all protected by X-Token auth."""

from datetime import date as date_type
from typing import Annotated

import aiosqlite
from fastapi import APIRouter, Depends, HTTPException, status

from auth import verify_token
from database import get_db
from schemas import MessageResponse, RecordCreate, RecordResponse

router: APIRouter = APIRouter(
    prefix="/records",
    tags=["records"],
    dependencies=[Depends(verify_token)],
)

DbConnection = Annotated[aiosqlite.Connection, Depends(get_db)]


def row_to_record(row: aiosqlite.Row) -> RecordResponse:
    """Convert a SQLite row into a RecordResponse, turning ISO TEXT back into a date."""
    return RecordResponse(
        id=row["id"],
        title=row["title"],
        amount=row["amount"],
        type=row["type"],
        date=date_type.fromisoformat(row["date"]),
        category=row["category"],
    )


@router.post("", response_model=RecordResponse, status_code=status.HTTP_201_CREATED)
async def create_record(record: RecordCreate, db: DbConnection) -> RecordResponse:
    """Insert a new record and return it with its generated id."""
    cursor: aiosqlite.Cursor = await db.execute(
        "INSERT INTO records (title, amount, type, date, category) VALUES (?, ?, ?, ?, ?)",
        (record.title, record.amount, record.type, record.date.isoformat(), record.category),
    )
    await db.commit()
    new_id: int | None = cursor.lastrowid
    await cursor.close()

    if new_id is None:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Record could not be created",
        )
    return RecordResponse(id=new_id, **record.model_dump())


@router.get("", response_model=list[RecordResponse])
async def list_records(db: DbConnection) -> list[RecordResponse]:
    """Return all records, or an empty list if the table is empty."""
    async with db.execute(
        "SELECT id, title, amount, type, date, category FROM records ORDER BY id"
    ) as cursor:
        rows = await cursor.fetchall()
    return [row_to_record(row) for row in rows]


@router.get("/{record_id}", response_model=RecordResponse)
async def get_record(record_id: int, db: DbConnection) -> RecordResponse:
    """Return a single record by id, or 404 if it does not exist."""
    async with db.execute(
        "SELECT id, title, amount, type, date, category FROM records WHERE id = ?",
        (record_id,),
    ) as cursor:
        row: aiosqlite.Row | None = await cursor.fetchone()

    if row is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Record with id {record_id} not found",
        )
    return row_to_record(row)


@router.delete("/{record_id}", response_model=MessageResponse)
async def delete_record(record_id: int, db: DbConnection) -> MessageResponse:
    """Delete a record by id, or 404 if it does not exist."""
    cursor: aiosqlite.Cursor = await db.execute(
        "DELETE FROM records WHERE id = ?",
        (record_id,),
    )
    await db.commit()
    deleted_count: int = cursor.rowcount
    await cursor.close()

    if deleted_count == 0:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Record with id {record_id} not found",
        )
    return MessageResponse(detail="Record deleted successfully")
