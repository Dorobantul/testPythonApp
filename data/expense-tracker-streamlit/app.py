from __future__ import annotations

from datetime import date

import pandas as pd
import streamlit as st

from src.database import add_expense, delete_expense, fetch_expenses, init_db
from src.services import total_spent, totals_by_category, totals_by_month

st.set_page_config(page_title="Expense Tracker", page_icon="💸", layout="wide")
init_db()

CATEGORIES = ["Food", "Transport", "Housing", "Shopping", "Health", "Entertainment", "Other"]

st.title("💸 Expense Tracker")
st.caption("A simple personal finance tracker built with Python, Streamlit and SQLite.")

with st.sidebar:
    st.header("Add expense")
    with st.form("expense_form", clear_on_submit=True):
        expense_date = st.date_input("Date", value=date.today())
        category = st.selectbox("Category", CATEGORIES)
        description = st.text_input("Description", placeholder="e.g. Groceries")
        amount = st.number_input("Amount (RON)", min_value=0.01, step=1.0, format="%.2f")
        submitted = st.form_submit_button("Add expense", use_container_width=True)
        if submitted:
            try:
                add_expense(expense_date.isoformat(), category, description, amount)
                st.success("Expense added.")
            except ValueError as exc:
                st.error(str(exc))

expenses = fetch_expenses()
df = pd.DataFrame(expenses)

if not df.empty:
    df["expense_date"] = pd.to_datetime(df["expense_date"])

col1, col2, col3 = st.columns(3)
col1.metric("Total spent", f"{total_spent(expenses):,.2f} RON")
col2.metric("Transactions", len(expenses))
current_month = date.today().strftime("%Y-%m")
monthly = totals_by_month(expenses)
col3.metric("This month", f"{monthly.get(current_month, 0.0):,.2f} RON")

st.divider()

left, right = st.columns(2)
with left:
    st.subheader("Spending by category")
    category_totals = totals_by_category(expenses)
    if category_totals:
        category_df = pd.DataFrame(
            {"Category": list(category_totals.keys()), "Amount": list(category_totals.values())}
        ).set_index("Category")
        st.bar_chart(category_df)
    else:
        st.info("Add an expense to see category totals.")

with right:
    st.subheader("Monthly spending")
    if monthly:
        monthly_df = pd.DataFrame(
            {"Month": list(monthly.keys()), "Amount": list(monthly.values())}
        ).set_index("Month")
        st.line_chart(monthly_df)
    else:
        st.info("Add an expense to see the monthly trend.")

st.subheader("Transactions")
if df.empty:
    st.info("No expenses yet. Add your first one from the sidebar.")
else:
    category_filter = st.multiselect("Filter categories", CATEGORIES)
    filtered_df = df.copy()
    if category_filter:
        filtered_df = filtered_df[filtered_df["category"].isin(category_filter)]

    display_df = filtered_df.rename(
        columns={
            "id": "ID",
            "expense_date": "Date",
            "category": "Category",
            "description": "Description",
            "amount": "Amount (RON)",
        }
    )
    display_df["Date"] = display_df["Date"].dt.date
    st.dataframe(display_df, use_container_width=True, hide_index=True)

    csv_data = display_df.to_csv(index=False).encode("utf-8")
    st.download_button(
        "Download CSV",
        data=csv_data,
        file_name="expenses.csv",
        mime="text/csv",
    )

    with st.expander("Delete a transaction"):
        expense_id = st.number_input("Transaction ID", min_value=1, step=1)
        if st.button("Delete", type="primary"):
            delete_expense(int(expense_id))
            st.success(f"Transaction #{int(expense_id)} deleted if it existed.")
            st.rerun()
