# Lisbon Budget Tracker

A small Streamlit app that categorizes bank transactions and summarizes spending
by month. It accepts CSV files with `Date`, `Description`, and `Amount` columns;
common header alternatives such as `Booking Date`, `Payee`, and `Transaction
Amount` are also recognized. Exports with a separate `Debit` column are
supported as well.

Negative `Amount` values count as spending, while positive values (such as
income) are excluded from spending totals. A separate `Debit` column is counted
as spending regardless of sign. Categories are assigned from merchant
description keywords, with unmatched transactions placed in `Other`.

Run the app with `streamlit run app.py`. Choose **Try sample data** to see the
dashboard with fictional transactions from `data/sample/transactions.csv`.
Install dependencies with `pip install -r requirements.txt`; run tests with
`pytest`.