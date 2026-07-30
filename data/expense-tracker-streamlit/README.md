# Expense Tracker — Streamlit

A portfolio-ready beginner Python project for tracking personal expenses.

## Features
- Add expenses with date, category, description and amount
- SQLite persistence
- Dashboard metrics
- Category and monthly charts
- Category filtering
- CSV export
- Transaction deletion
- Unit tests with pytest

## Tech stack
Python, Streamlit, SQLite, pandas, pytest

## Run locally
```bash
python -m venv .venv
# Windows
.venv\\Scripts\\activate
# macOS/Linux
source .venv/bin/activate

pip install -r requirements.txt
streamlit run app.py
```

## Tests
```bash
pytest
```

## Deploy to Streamlit Community Cloud
1. Create a GitHub repository and push this project.
2. Sign in at Streamlit Community Cloud with GitHub.
3. Create an app and select the repository.
4. Use `app.py` as the entrypoint.
5. Deploy.

> Note: SQLite storage on Community Cloud is suitable for a demo portfolio app, but local files may not be durable across app restarts/redeploys. For production, use a managed database such as PostgreSQL.
