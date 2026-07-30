from __future__ import annotations

from datetime import date
from pydantic import BaseModel, Field, field_validator

CATEGORIES = ["Food", "Transport", "Housing", "Shopping", "Health", "Entertainment", "Other"]


class ExpenseCreate(BaseModel):
    expense_date: date
    category: str
    description: str = Field(min_length=1, max_length=200)
    amount: float = Field(gt=0)

    @field_validator("category")
    @classmethod
    def validate_category(cls, value: str) -> str:
        if value not in CATEGORIES:
            raise ValueError(f"Category must be one of: {', '.join(CATEGORIES)}")
        return value

    @field_validator("description")
    @classmethod
    def trim_description(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("Description cannot be empty")
        return value


class ExpenseUpdate(BaseModel):
    expense_date: date | None = None
    category: str | None = None
    description: str | None = Field(default=None, min_length=1, max_length=200)
    amount: float | None = Field(default=None, gt=0)

    @field_validator("category")
    @classmethod
    def validate_category(cls, value: str | None) -> str | None:
        if value is not None and value not in CATEGORIES:
            raise ValueError(f"Category must be one of: {', '.join(CATEGORIES)}")
        return value

    @field_validator("description")
    @classmethod
    def trim_description(cls, value: str | None) -> str | None:
        if value is None:
            return None
        value = value.strip()
        if not value:
            raise ValueError("Description cannot be empty")
        return value


class ExpenseOut(BaseModel):
    id: int
    expense_date: str
    category: str
    description: str
    amount: float
    created_at: str


class SummaryOut(BaseModel):
    total_spent: float
    transaction_count: int
    current_month_total: float
    by_category: dict[str, float]
    by_month: dict[str, float]
