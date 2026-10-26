import pandas as pd
import pytest

from src.document.ingestion_engine import DocumentIngestionEngine


def test_csv_rows_are_normalized_and_invalid_amounts_are_skipped():
    data = pd.DataFrame(
        {
            "Transaction Date": ["2026-01-02", "2026-01-03", "2026-01-04"],
            "Description": ["Fuel", "Groceries", "Bad row"],
            "Amount (ZAR)": ["-125.50", "240", "not-a-number"],
        }
    )

    assert DocumentIngestionEngine().parse_to_standard_format(data) == [
        {"date": "2026-01-02", "description": "Fuel", "amount": -125.5},
        {"date": "2026-01-03", "description": "Groceries", "amount": 240.0},
    ]


def test_transaction_date_is_not_used_as_the_description():
    data = pd.DataFrame(
        {
            "Transaction Date": ["2026-01-02"],
            "Transaction Details": ["Fuel"],
            "Transaction Amount": [125.0],
        }
    )

    record = DocumentIngestionEngine().parse_to_standard_format(data)[0]

    assert record["description"] == "Fuel"


def test_debit_and_credit_columns_become_signed_amounts():
    data = pd.DataFrame(
        {
            "Details": ["Fuel", "Fare"],
            "Debit": [125.0, None],
            "Credit": [None, 500.0],
        }
    )

    records = DocumentIngestionEngine().parse_to_standard_format(data)

    assert [record["amount"] for record in records] == [-125.0, 500.0]
    assert [record["description"] for record in records] == ["Fuel", "Fare"]


def test_text_parser_extracts_currency_without_treating_item_quantities_as_amounts():
    text = "WHITE STAR MAIZE 5KG R68.99\nTOTAL 207.95\nACCOUNT 123456"

    records = DocumentIngestionEngine().parse_to_standard_format(text)

    assert [record["amount"] for record in records] == [68.99, 207.95]


def test_csv_without_an_amount_column_has_a_clear_error():
    with pytest.raises(ValueError, match="amount column"):
        DocumentIngestionEngine().parse_to_standard_format(
            pd.DataFrame({"Description": ["Fuel"]})
        )
