from __future__ import annotations

import os
from datetime import date

import pandas as pd
import requests
import streamlit as st

API_URL = os.getenv("EXPENSE_API_URL", "http://127.0.0.1:8000")
TIMEOUT = 5

st.set_page_config(page_title="Expense Tracker", page_icon="💸", layout="wide")
st.title("💸 Expense Tracker")
st.caption("Streamlit frontend + FastAPI backend + SQLite")


def api_request(method: str, path: str, **kwargs):
    try:
        response = requests.request(method, f"{API_URL}{path}", timeout=TIMEOUT, **kwargs)
        if response.status_code == 204:
            return None
        response.raise_for_status()
        return response.json()
    except requests.RequestException as exc:
        st.error(f"Backend unavailable: {exc}")
        return None


health = api_request("GET", "/health")
if not health:
    st.stop()

category_payload = api_request("GET", "/api/v1/categories") or {"categories": []}
categories = category_payload["categories"]

with st.sidebar:
    st.header("Add expense")
    with st.form("expense_form", clear_on_submit=True):
        expense_date = st.date_input("Date", value=date.today())
        category = st.selectbox("Category", categories)
        description = st.text_input("Description", placeholder="e.g. Groceries")
        amount = st.number_input("Amount (RON)", min_value=0.01, step=1.0, format="%.2f")
        submitted = st.form_submit_button("Add expense", use_container_width=True)
        if submitted:
            result = api_request(
                "POST",
                "/api/v1/expenses",
                json={
                    "expense_date": expense_date.isoformat(),
                    "category": category,
                    "description": description,
                    "amount": amount,
                },
            )
            if result:
                st.success("Expense added.")
                st.rerun()

summary = api_request("GET", "/api/v1/summary") or {
    "total_spent": 0,
    "transaction_count": 0,
    "current_month_total": 0,
    "by_category": {},
    "by_month": {},
}
expenses = api_request("GET", "/api/v1/expenses") or []
df = pd.DataFrame(expenses)
if not df.empty:
    df["expense_date"] = pd.to_datetime(df["expense_date"])

col1, col2, col3 = st.columns(3)
col1.metric("Total spent", f"{summary['total_spent']:,.2f} RON")
col2.metric("Transactions", summary["transaction_count"])
col3.metric("This month", f"{summary['current_month_total']:,.2f} RON")

st.divider()
left, right = st.columns(2)
with left:
    st.subheader("Spending by category")
    values = summary["by_category"]
    if values:
        chart = pd.DataFrame({"Category": values.keys(), "Amount": values.values()}).set_index("Category")
        st.bar_chart(chart)
    else:
        st.info("Add an expense to see category totals.")

with right:
    st.subheader("Monthly spending")
    values = summary["by_month"]
    if values:
        chart = pd.DataFrame({"Month": values.keys(), "Amount": values.values()}).set_index("Month")
        st.line_chart(chart)
    else:
        st.info("Add an expense to see the monthly trend.")

st.subheader("Transactions")
if df.empty:
    st.info("No expenses yet. Add your first one from the sidebar.")
else:
    category_filter = st.multiselect("Filter categories", categories)
    filtered = df.copy()
    if category_filter:
        filtered = filtered[filtered["category"].isin(category_filter)]

    display = filtered.rename(columns={
        "id": "ID", "expense_date": "Date", "category": "Category",
        "description": "Description", "amount": "Amount (RON)", "created_at": "Created at"
    })
    display["Date"] = display["Date"].dt.date
    st.dataframe(display, use_container_width=True, hide_index=True)
    st.download_button("Download CSV", display.to_csv(index=False).encode("utf-8"), "expenses.csv", "text/csv")

    with st.expander("Delete a transaction"):
        expense_id = st.number_input("Transaction ID", min_value=1, step=1)
        if st.button("Delete", type="primary"):
            api_request("DELETE", f"/api/v1/expenses/{int(expense_id)}")
            st.success(f"Transaction #{int(expense_id)} deleted.")
            st.rerun()
