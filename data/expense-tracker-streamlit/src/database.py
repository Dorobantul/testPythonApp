from __future__ import annotations

import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Iterator

DB_PATH = Path(__file__).resolve().parent.parent / "expenses.db"


@contextmanager
def get_connection(db_path: Path | str = DB_PATH) -> Iterator[sqlite3.Connection]:
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def init_db(db_path: Path | str = DB_PATH) -> None:
    with get_connection(db_path) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS expenses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                expense_date TEXT NOT NULL,
                category TEXT NOT NULL,
                description TEXT NOT NULL,
                amount REAL NOT NULL CHECK(amount > 0),
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
            """
        )


def add_expense(expense_date: str, category: str, description: str, amount: float,
                db_path: Path | str = DB_PATH) -> int:
    if amount <= 0:
        raise ValueError("Amount must be greater than zero.")
    if not category.strip():
        raise ValueError("Category is required.")
    if not description.strip():
        raise ValueError("Description is required.")

    with get_connection(db_path) as conn:
        cursor = conn.execute(
            "INSERT INTO expenses (expense_date, category, description, amount) VALUES (?, ?, ?, ?)",
            (expense_date, category.strip(), description.strip(), round(float(amount), 2)),
        )
        return int(cursor.lastrowid)


def delete_expense(expense_id: int, db_path: Path | str = DB_PATH) -> None:
    with get_connection(db_path) as conn:
        conn.execute("DELETE FROM expenses WHERE id = ?", (expense_id,))


def fetch_expenses(db_path: Path | str = DB_PATH) -> list[dict]:
    with get_connection(db_path) as conn:
        rows = conn.execute(
            "SELECT id, expense_date, category, description, amount FROM expenses ORDER BY expense_date DESC, id DESC"
        ).fetchall()
    return [dict(row) for row in rows]
