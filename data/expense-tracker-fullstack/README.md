# Expense Tracker — Streamlit + FastAPI

Portfolio project with a Streamlit frontend, a FastAPI REST backend and SQLite persistence.

## Architecture

```text
Streamlit UI :8501
      |
      | HTTP / JSON
      v
FastAPI API :8000
      |
      v
SQLite data/expenses.db
```

## REST routes

| Method | Route | Purpose |
|---|---|---|
| GET | `/health` | Health check |
| GET | `/api/v1/categories` | List allowed categories |
| GET | `/api/v1/expenses` | List expenses; optional `?category=Food` |
| POST | `/api/v1/expenses` | Create expense |
| GET | `/api/v1/expenses/{id}` | Get one expense |
| PUT | `/api/v1/expenses/{id}` | Update an expense |
| DELETE | `/api/v1/expenses/{id}` | Delete an expense |
| GET | `/api/v1/summary` | Totals and analytics |

Interactive API docs are available at `http://127.0.0.1:8000/docs` while the backend is running.

## Run locally

### 1. Create the environment

```bash
python -m venv .venv
```

Windows:

```bat
.venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Start backend

```bash
python -m uvicorn backend.main:app --reload --host 127.0.0.1 --port 8000
```

or double-click `run_backend.bat` on Windows.

### 3. Start frontend in a second terminal

```bash
python -m streamlit run frontend/app.py
```

or double-click `run_frontend.bat`.

Open `http://localhost:8501`.

## Example POST

```json
{
  "expense_date": "2026-07-30",
  "category": "Food",
  "description": "Groceries",
  "amount": 125.50
}
```

## Tests

```bash
pytest -q
```
