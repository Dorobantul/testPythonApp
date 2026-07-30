from __future__ import annotations

from contextlib import asynccontextmanager
from datetime import date
from fastapi import FastAPI, HTTPException, Query, status
from fastapi.middleware.cors import CORSMiddleware

from backend.database import init_db
from backend.repository import create_expense, delete_expense, get_expense, list_expenses, update_expense
from backend.schemas import CATEGORIES, ExpenseCreate, ExpenseOut, ExpenseUpdate, SummaryOut

@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(
    title="Expense Tracker API",
    version="1.0.0",
    description="Local REST API used by the Streamlit Expense Tracker UI.",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:8501", "http://127.0.0.1:8501"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health", tags=["System"])
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/api/v1/categories", tags=["Categories"])
def categories() -> dict[str, list[str]]:
    return {"categories": CATEGORIES}


@app.get("/api/v1/expenses", response_model=list[ExpenseOut], tags=["Expenses"])
def expenses(category: str | None = Query(default=None)) -> list[dict]:
    return list_expenses(category=category)


@app.post("/api/v1/expenses", response_model=ExpenseOut, status_code=status.HTTP_201_CREATED, tags=["Expenses"])
def add_expense(payload: ExpenseCreate) -> dict:
    return create_expense(payload)


@app.get("/api/v1/expenses/{expense_id}", response_model=ExpenseOut, tags=["Expenses"])
def expense_by_id(expense_id: int) -> dict:
    expense = get_expense(expense_id)
    if not expense:
        raise HTTPException(status_code=404, detail="Expense not found")
    return expense


@app.put("/api/v1/expenses/{expense_id}", response_model=ExpenseOut, tags=["Expenses"])
def edit_expense(expense_id: int, payload: ExpenseUpdate) -> dict:
    expense = update_expense(expense_id, payload)
    if not expense:
        raise HTTPException(status_code=404, detail="Expense not found")
    return expense


@app.delete("/api/v1/expenses/{expense_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["Expenses"])
def remove_expense(expense_id: int) -> None:
    if not delete_expense(expense_id):
        raise HTTPException(status_code=404, detail="Expense not found")


@app.get("/api/v1/summary", response_model=SummaryOut, tags=["Analytics"])
def summary() -> dict:
    rows = list_expenses()
    total = round(sum(float(row["amount"]) for row in rows), 2)
    current_month = date.today().strftime("%Y-%m")
    by_category: dict[str, float] = {}
    by_month: dict[str, float] = {}
    for row in rows:
        amount = float(row["amount"])
        category = row["category"]
        month = row["expense_date"][:7]
        by_category[category] = round(by_category.get(category, 0.0) + amount, 2)
        by_month[month] = round(by_month.get(month, 0.0) + amount, 2)
    return {
        "total_spent": total,
        "transaction_count": len(rows),
        "current_month_total": by_month.get(current_month, 0.0),
        "by_category": dict(sorted(by_category.items())),
        "by_month": dict(sorted(by_month.items())),
    }
