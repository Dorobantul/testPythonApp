from __future__ import annotations

from backend.database import get_connection
from backend.schemas import ExpenseCreate, ExpenseUpdate


def list_expenses(category: str | None = None) -> list[dict]:
    sql = "SELECT * FROM expenses"
    params: tuple = ()
    if category:
        sql += " WHERE category = ?"
        params = (category,)
    sql += " ORDER BY expense_date DESC, id DESC"
    with get_connection() as conn:
        rows = conn.execute(sql, params).fetchall()
        return [dict(row) for row in rows]


def get_expense(expense_id: int) -> dict | None:
    with get_connection() as conn:
        row = conn.execute("SELECT * FROM expenses WHERE id = ?", (expense_id,)).fetchone()
        return dict(row) if row else None


def create_expense(payload: ExpenseCreate) -> dict:
    with get_connection() as conn:
        cursor = conn.execute(
            "INSERT INTO expenses (expense_date, category, description, amount) VALUES (?, ?, ?, ?)",
            (payload.expense_date.isoformat(), payload.category, payload.description, payload.amount),
        )
        conn.commit()
        row = conn.execute("SELECT * FROM expenses WHERE id = ?", (cursor.lastrowid,)).fetchone()
        return dict(row)


def update_expense(expense_id: int, payload: ExpenseUpdate) -> dict | None:
    existing = get_expense(expense_id)
    if not existing:
        return None
    updates = payload.model_dump(exclude_unset=True)
    if not updates:
        return existing
    if "expense_date" in updates and updates["expense_date"] is not None:
        updates["expense_date"] = updates["expense_date"].isoformat()
    fields = ", ".join(f"{key} = ?" for key in updates)
    values = list(updates.values()) + [expense_id]
    with get_connection() as conn:
        conn.execute(f"UPDATE expenses SET {fields} WHERE id = ?", values)
        conn.commit()
    return get_expense(expense_id)


def delete_expense(expense_id: int) -> bool:
    with get_connection() as conn:
        cursor = conn.execute("DELETE FROM expenses WHERE id = ?", (expense_id,))
        conn.commit()
        return cursor.rowcount > 0
