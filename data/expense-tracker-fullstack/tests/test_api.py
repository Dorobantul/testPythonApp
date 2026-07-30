import os
from pathlib import Path

TEST_DB = Path(__file__).parent / "test_expenses.db"
os.environ["EXPENSE_DB_PATH"] = str(TEST_DB)

from fastapi.testclient import TestClient
from backend.main import app

client = TestClient(app)


def setup_function():
    if TEST_DB.exists():
        TEST_DB.unlink()


def test_health():
    assert client.get("/health").json() == {"status": "ok"}


def test_expense_crud_and_summary():
    payload = {"expense_date": "2026-07-30", "category": "Food", "description": "Lunch", "amount": 42.5}
    created = client.post("/api/v1/expenses", json=payload)
    assert created.status_code == 201
    expense_id = created.json()["id"]

    fetched = client.get(f"/api/v1/expenses/{expense_id}")
    assert fetched.status_code == 200
    assert fetched.json()["description"] == "Lunch"

    updated = client.put(f"/api/v1/expenses/{expense_id}", json={"amount": 50})
    assert updated.status_code == 200
    assert updated.json()["amount"] == 50

    summary = client.get("/api/v1/summary").json()
    assert summary["total_spent"] == 50
    assert summary["transaction_count"] == 1
    assert summary["by_category"]["Food"] == 50

    deleted = client.delete(f"/api/v1/expenses/{expense_id}")
    assert deleted.status_code == 204
    assert client.get(f"/api/v1/expenses/{expense_id}").status_code == 404
