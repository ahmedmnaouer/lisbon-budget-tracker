from io import StringIO

import pandas as pd
import pytest

from budget_tracker import (
    CATEGORIES,
    categorize_description,
    load_transactions,
    monthly_totals,
    process_transactions,
)


@pytest.mark.parametrize(
    ("description", "category"),
    [
        ("Lidl supermarket", "Groceries"),
        ("Metro pass", "Transport"),
        ("Monthly rent", "Rent"),
        ("Cafe lunch", "Eating out"),
        ("Uber Eats order", "Eating out"),
        ("Local bookshop", "Other"),
    ],
)
def test_categorize_description(description, category):
    assert categorize_description(description) == category


def test_process_transactions_handles_signed_amounts_and_months():
    data = pd.DataFrame(
        {
            "Date": ["2025-01-02", "2025-01-15", "2025-02-01"],
            "Description": ["Lidl", "Salary", "Restaurant"],
            "Amount": [-20, 1200, -30],
        }
    )

    result = process_transactions(data)

    assert result["month"].tolist() == ["2025-01", "2025-01", "2025-02"]
    assert result["spending"].tolist() == [20, 0, 30]
    assert result["category"].tolist() == ["Groceries", "Other", "Eating out"]


def test_process_transactions_supports_separate_debit_column():
    result = process_transactions(
        pd.DataFrame(
            {
                "Booking Date": ["2025-01-02"],
                "Payee": ["Monthly rent"],
                "Debit": [800],
                "Credit": [None],
            }
        )
    )

    assert result.loc[0, "spending"] == 800
    assert result.loc[0, "category"] == "Rent"


def test_amount_column_takes_precedence_when_debit_is_also_present():
    result = process_transactions(
        pd.DataFrame(
            {
                "Date": ["2025-01-02"],
                "Description": ["Lidl"],
                "Amount": [-20],
                "Debit": [99],
            }
        )
    )

    assert result.loc[0, "spending"] == 20


def test_process_transactions_parses_day_first_dates():
    result = process_transactions(
        pd.DataFrame(
            {
                "Date": ["05/02/2025"],
                "Description": ["Monthly rent"],
                "Amount": [-800],
            }
        )
    )

    assert result.loc[0, "date"] == pd.Timestamp("2025-02-05")


def test_monthly_totals_include_all_categories_and_ignore_income():
    transactions = process_transactions(
        pd.DataFrame(
            {
                "Date": ["2025-01-02", "2025-01-10", "2025-02-01"],
                "Description": ["Lidl", "Salary", "Restaurant"],
                "Amount": [-20, 1000, -30],
            }
        )
    )

    totals = monthly_totals(transactions)

    assert totals.columns.tolist() == CATEGORIES
    assert totals.loc["2025-01", "Groceries"] == 20
    assert totals.loc["2025-01"].sum() == 20
    assert totals.loc["2025-02", "Eating out"] == 30


def test_load_transactions_rejects_missing_columns():
    with pytest.raises(ValueError, match="Date, Description, Amount"):
        load_transactions(StringIO("Date,Description\n2025-01-01,Shop\n"))


def test_process_transactions_rejects_invalid_amounts():
    with pytest.raises(ValueError, match="invalid or missing"):
        process_transactions(
            pd.DataFrame(
                {"Date": ["2025-01-01"], "Description": ["Shop"], "Amount": ["oops"]}
            )
        )
