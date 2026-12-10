"""Pydantic models for request validation and response serialization."""

import re
from datetime import date as date_type
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator

ISO_DATE_PATTERN: re.Pattern[str] = re.compile(r"^\d{4}-\d{2}-\d{2}$")


class RecordCreate(BaseModel):
    """Request body for creating a record. The client never sends an id."""

    model_config = ConfigDict(str_strip_whitespace=True)

    title: str = Field(..., min_length=3, max_length=100, examples=["Monthly salary"])
    amount: float = Field(..., gt=0, examples=[2500.0])
    type: Literal["income", "expense"] = Field(..., examples=["income"])
    date: date_type = Field(..., description="Date in YYYY-MM-DD format", examples=["2024-05-01"])
    category: str = Field(..., min_length=1, examples=["salary"])

    @field_validator("date", mode="before")
    @classmethod
    def date_must_be_iso_string(cls, value: object) -> object:
        """Only accept YYYY-MM-DD strings (or real date objects), not timestamps."""
        if isinstance(value, date_type):
            return value
        if not isinstance(value, str) or not ISO_DATE_PATTERN.match(value):
            raise ValueError("date must be a string in YYYY-MM-DD format")
        return value


class RecordResponse(RecordCreate):
    """Response body for a record. Same fields as RecordCreate plus the database id."""

    id: int = Field(..., examples=[1])


class MessageResponse(BaseModel):
    """Simple confirmation message, used by DELETE."""

    detail: str = Field(..., examples=["Record deleted successfully"])
