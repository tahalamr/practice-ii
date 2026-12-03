"""Load, validate, and summarise transaction CSVs with pandas."""
from pathlib import Path
import warnings

import pandas as pd

from .storage import CSV_HEADER
from .validation import ValidationError, build_transaction


def load_transactions(path):
    try:
        # Keep IDs and other fields as text until their values have been checked.
        with warnings.catch_warnings():
            warnings.simplefilter("error", pd.errors.ParserWarning)
            raw = pd.read_csv(path, dtype=str, keep_default_na=False, index_col=False)
    except FileNotFoundError:
        raise ValidationError(f"CSV file not found: {path}")
    except pd.errors.EmptyDataError:
        raise ValidationError(f"CSV file is empty: {path}")
    except (pd.errors.ParserError, pd.errors.ParserWarning, UnicodeError) as error:
        raise ValidationError(f"Could not read CSV: {error}")

    missing = [column for column in CSV_HEADER if column not in raw.columns]
    if missing:
        raise ValidationError("Missing columns: " + ", ".join(missing))
    if raw.empty:
        raise ValidationError("The CSV has headers but no transactions.")

    duplicate_ids = raw["id"].str.strip().duplicated(keep=False)
    valid = []
    errors = []
    for index, row in raw[CSV_HEADER].iterrows():
        reasons = []
        if duplicate_ids[index] and row["id"].strip():
            reasons.append(f"duplicate ID {row['id'].strip()!r}")
        try:
            transaction = build_transaction(*row.tolist())
            if row["date"].strip() != transaction.date:
                reasons.append("date must use YYYY-MM-DD.")
        except ValidationError as error:
            reasons.append(str(error))
        if reasons:
            errors.append(f"Record {index + 1}: " + "; ".join(reasons))
        else:
            valid.append(vars(transaction))

    transactions = pd.DataFrame(valid, columns=CSV_HEADER)
    transactions["month"] = transactions["date"].astype(str).str.slice(0, 7)
    return transactions, errors


def filter_transactions(transactions, month=None, category=None):
    if month:
        transactions = transactions[transactions["month"] == month]
    if category:
        transactions = transactions[transactions["category"] == category]
    return transactions


def totals(transactions, group_columns):
    rows = transactions.assign(
        income=transactions["amount"].where(transactions["kind"] == "income", 0.0),
        expenses=transactions["amount"].where(transactions["kind"] == "expense", 0.0),
    )
    result = rows.groupby(group_columns, as_index=False).agg(
        transaction_count=("id", "size"),
        income=("income", "sum"),
        expenses=("expenses", "sum"),
    )
    result["balance"] = (result["income"] - result["expenses"]).round(2)
    return result.round(2)


def category_ranking(transactions):
    expenses = transactions[transactions["kind"] == "expense"]
    ranking = expenses.groupby(["currency", "category"], as_index=False).agg(
        expenses=("amount", "sum")
    )
    currency_totals = ranking.groupby("currency")["expenses"].transform("sum")
    ranking["percentage"] = (100 * ranking["expenses"] / currency_totals).round(2)
    return ranking.sort_values(["currency", "expenses", "category"],
                               ascending=[True, False, True]).round(2)


def export_reports(transactions, directory):
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    monthly = directory / "monthly_summary.csv"
    categories = directory / "category_ranking.csv"
    if monthly.exists() or categories.exists():
        raise ValidationError("A report already exists. Choose a new output directory.")
    totals(transactions, ["currency", "month"]).to_csv(
        monthly, index=False, mode="x", float_format="%.2f"
    )
    category_ranking(transactions).to_csv(
        categories, index=False, mode="x", float_format="%.2f"
    )
    return monthly, categories
