"""Streamlit interface for the monthly budget tracker."""

from pathlib import Path

import pandas as pd
import streamlit as st

from budget_tracker import load_transactions, monthly_totals, process_transactions

SAMPLE_FILE = Path(__file__).parent / "data" / "sample" / "transactions.csv"

st.set_page_config(page_title="Monthly Budget Tracker", page_icon="💶", layout="wide")
st.title("Monthly Budget Tracker")
st.write("Categorize your spending and review monthly totals.")

source = st.radio("Transactions", ["Upload a bank CSV", "Try sample data"], horizontal=True)
transactions = None

if source == "Upload a bank CSV":
    uploaded_file = st.file_uploader("Choose a CSV file", type="csv")
    if uploaded_file is not None:
        try:
            transactions = load_transactions(uploaded_file)
        except ValueError as error:
            st.error(str(error))
else:
    try:
        transactions = process_transactions(pd.read_csv(SAMPLE_FILE))
    except (OSError, ValueError) as error:
        st.error(f"Could not load sample data: {error}")

if transactions is not None:
    totals = monthly_totals(transactions)
    total_spending = transactions["spending"].sum()
    st.metric("Total spending", f"€{total_spending:,.2f}")
    st.subheader("Monthly spending by category")
    st.bar_chart(totals)
    st.dataframe(totals.style.format("€{:,.2f}"), use_container_width=True)
    st.subheader("Categorized transactions")
    st.dataframe(transactions, use_container_width=True, hide_index=True)
    st.download_button(
        "Download categorized CSV",
        data=transactions.to_csv(index=False).encode("utf-8"),
        file_name="categorized_transactions.csv",
        mime="text/csv",
    )
else:
    st.info(
        "Upload a CSV with Date, Description, and Amount columns. "
        "Negative amounts are treated as spending; positive amounts are treated as income. "
        "A separate Debit column is also supported."
    )
