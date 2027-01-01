"""CSV loading and spending categorization for the budget tracker."""

import re
from typing import BinaryIO

import pandas as pd

CATEGORIES = ["Groceries", "Transport", "Rent", "Eating out", "Other"]

_CATEGORY_KEYWORDS = {
    "Groceries": (
        "aldi",
        "auchan",
        "continente",
        "grocery",
        "lidl",
        "mercadona",
        "minipreco",
        "pingo doce",
        "supermarket",
        "tesco",
    ),
    "Transport": (
        "bolt",
        "carris",
        "cp ",
        "fuel",
        "galp",
        "metro",
        "parking",
        "petrol",
        "repsol",
        "taxi",
        "train",
        "uber",
    ),
    "Rent": ("landlord", "rent", "renda", "senhorio"),
    "Eating out": (
        "burger king",
        "cafe",
        "glovo",
        "kfc",
        "mcdonald",
        "pizza",
        "restaurant",
        "starbucks",
        "sushi",
        "takeaway",
        "uber eats",
    ),
}

_COLUMN_ALIASES = {
    "date": {"date", "transaction date", "booking date", "value date"},
    "description": {
        "description",
        "merchant",
        "payee",
        "details",
        "transaction description",
    },
    "amount": {"amount", "transaction amount"},
    "debit": {"debit", "withdrawal", "withdrawals"},
}


def categorize_description(description: object) -> str:
    """Assign a transaction description to one of the supported categories."""
    text = str(description).casefold() if pd.notna(description) else ""
    if "uber eats" in text:
        return "Eating out"
    for category, keywords in _CATEGORY_KEYWORDS.items():
        if any(keyword in text for keyword in keywords):
            return category
    return "Other"


def _canonical_columns(columns: pd.Index) -> dict[str, object]:
    canonical = {}
    for column in columns:
        normalized = re.sub(r"[^a-z0-9]+", " ", str(column).casefold()).strip()
        for name, aliases in _COLUMN_ALIASES.items():
            if normalized in aliases:
                canonical.setdefault(name, column)
    return canonical


def process_transactions(data: pd.DataFrame) -> pd.DataFrame:
    """Validate and normalize a bank CSV dataframe.

    Amount columns use the common signed convention: negative amounts are
    spending and positive amounts are income. A separate Debit column is
    treated as spending regardless of sign.
    """
    columns = _canonical_columns(data.columns)
    missing = {"date", "description"} - columns.keys()
    if missing or not ({"amount", "debit"} & columns.keys()):
        required = ["Date", "Description", "Amount (or Debit)"]
        raise ValueError(f"CSV must contain {', '.join(required)} columns.")

    uses_debit = "amount" not in columns
    amount_column = columns.get("amount", columns.get("debit"))
    date_values = data[columns["date"]].astype("string").str.strip()
    iso_dates = date_values.str.match(r"^\d{4}-\d{2}-\d{2}(?:$|[T ])", na=False)
    dates = pd.Series(pd.NaT, index=data.index, dtype="datetime64[ns]")
    dates.loc[iso_dates] = pd.to_datetime(
        date_values.loc[iso_dates], errors="coerce", format="ISO8601"
    )
    dates.loc[~iso_dates] = pd.to_datetime(
        date_values.loc[~iso_dates],
        errors="coerce",
        format="mixed",
        dayfirst=True,
    )
    result = pd.DataFrame(
        {
            "date": dates,
            "description": data[columns["description"]].fillna("").astype(str).str.strip(),
            "amount": pd.to_numeric(data[amount_column], errors="coerce"),
        }
    )
    invalid_dates = result["date"].isna()
    invalid_amounts = result["amount"].isna()
    if invalid_dates.any() or invalid_amounts.any():
        raise ValueError(
            "CSV contains invalid or missing dates or amounts "
            f"(rows: {int((invalid_dates | invalid_amounts).sum())})."
        )

    if uses_debit:
        result["spending"] = result["amount"].abs()
    else:
        result["spending"] = result["amount"].clip(upper=0).abs()
    result["category"] = result["description"].map(categorize_description)
    result["month"] = result["date"].dt.to_period("M").astype(str)
    return result


def load_transactions(file: BinaryIO) -> pd.DataFrame:
    """Read a CSV file-like object and return normalized transactions."""
    try:
        data = pd.read_csv(file)
    except (pd.errors.ParserError, UnicodeDecodeError) as error:
        raise ValueError("Could not read the uploaded file as a CSV.") from error
    return process_transactions(data)


def monthly_totals(transactions: pd.DataFrame) -> pd.DataFrame:
    """Return spending by month with a column for each supported category."""
    if transactions.empty:
        return pd.DataFrame(columns=CATEGORIES).rename_axis("month")
    return (
        transactions.groupby(["month", "category"])["spending"]
        .sum()
        .unstack(fill_value=0)
        .reindex(columns=CATEGORIES, fill_value=0)
        .sort_index()
    )
