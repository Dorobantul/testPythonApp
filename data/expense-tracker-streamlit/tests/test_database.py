from pathlib import Path

import pytest

from src.database import add_expense, fetch_expenses, init_db


def test_add_and_fetch_expense(tmp_path: Path):
    db = tmp_path / "test.db"
    init_db(db)
    expense_id = add_expense("2026-07-30", "Food", "Dinner", 42.5, db)
    rows = fetch_expenses(db)

    assert expense_id == 1
    assert len(rows) == 1
    assert rows[0]["description"] == "Dinner"
    assert rows[0]["amount"] == 42.5


def test_rejects_invalid_amount(tmp_path: Path):
    db = tmp_path / "test.db"
    init_db(db)
    with pytest.raises(ValueError):
        add_expense("2026-07-30", "Food", "Dinner", 0, db)
