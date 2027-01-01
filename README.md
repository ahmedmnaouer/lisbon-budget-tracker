# Lisbon Budget Tracker

A lightweight Streamlit dashboard for turning a bank CSV export into an
easy-to-scan view of categorized spending by month. Upload a CSV, review the
automatic categories and totals, then download the categorized transactions.

## Dashboard preview

<!-- Replace this placeholder with a screenshot of the running dashboard. -->
![Dashboard screenshot placeholder](docs/dashboard-screenshot.png)

## Features

- Import a bank transaction CSV or explore the dashboard with fictional sample
  transactions.
- Categorize merchant descriptions as **Groceries**, **Transport**, **Rent**,
  **Eating out**, or **Other**.
- Compare monthly spending totals across categories.
- Review normalized transactions and download them as a categorized CSV.
- Exclude income from spending totals when it is represented by a positive
  amount.

Categories are assigned using merchant-description keywords; unrecognized
transactions go to **Other**. This is a simple, transparent heuristic, not a
bank integration or a machine-learning classifier.

## Get started

You'll need Python installed. From the project directory, install the
dependencies and start the dashboard:

```bash
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Choose **Upload a bank CSV** to import your transactions, or **Try sample data**
to preview the dashboard with the fictional data in
`data/sample/transactions.csv`.

## CSV format

The app expects a header row with a date, transaction description, and amount.
For example:

```csv
Date,Description,Amount
2025-01-02,Continente grocery shop,-64.32
2025-01-03,Carris metro pass,-40.00
2025-01-14,Salary payment,2200.00
```

Negative `Amount` values count as spending; positive values are treated as
income and excluded from spending totals. If the export has no signed `Amount`
column, a separate `Debit` column can be used instead. When both are present,
`Amount` takes precedence.

Common header alternatives are supported: `Transaction Date`, `Booking Date`,
or `Value Date` for the date; `Merchant`, `Payee`, `Details`, or
`Transaction Description` for the description; `Transaction Amount` for the
amount; and `Withdrawal` or `Withdrawals` for debit. Dates may use ISO
(`YYYY-MM-DD`) or day-first formats.

## Run the tests

Install dependencies as shown above, then run:

```bash
python -m pytest
```

## Project structure

```text
.
├── app.py                       # Streamlit dashboard
├── budget_tracker.py            # CSV validation, categorization, and totals
├── data/
│   └── sample/
│       └── transactions.csv     # Fictional demo transactions
├── tests/
│   └── test_budget_tracker.py   # CSV processing and totals tests
└── requirements.txt             # Runtime and test dependencies
```
