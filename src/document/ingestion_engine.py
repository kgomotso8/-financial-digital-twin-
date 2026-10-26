import re
from datetime import date
from pathlib import Path
from typing import Any, Dict, List, Union
import io

import pandas as pd
import pypdf
import pytesseract
from PIL import Image


class DocumentIngestionEngine:
    """
    Enterprise Ingestion Engine for the Financial Digital Twin.
    Handles CSV, PDF, and Image (OCR) data extraction.
    """

    @staticmethod
    def ingest_csv(file_path: Union[str, Path]) -> pd.DataFrame:
        """Parse CSV financial statements into a pandas DataFrame."""
        return pd.read_csv(file_path)

    @staticmethod
    def ingest_pdf(file_path: Union[str, Path, bytes]) -> str:
        """Extract raw text from PDF statements."""
        if isinstance(file_path, bytes):
            reader = pypdf.PdfReader(io.BytesIO(file_path))
        else:
            reader = pypdf.PdfReader(file_path)
        return "\n".join(page.extract_text() or "" for page in reader.pages)

    @staticmethod
    def ingest_image(image_file: Union[str, Path, bytes]) -> str:
        """
        Perform OCR on pictures of bank statements or till slips.
        Requires Tesseract OCR to be installed on the system.
        """
        if isinstance(image_file, bytes):
            img = Image.open(io.BytesIO(image_file))
        else:
            img = Image.open(image_file)

        try:
            return pytesseract.image_to_string(img)
        except pytesseract.TesseractNotFoundError as exc:
            raise RuntimeError(
                "Tesseract OCR is not installed. Install it to process image uploads."
            ) from exc
        except pytesseract.TesseractError as exc:
            raise RuntimeError(f"Image OCR failed: {exc}") from exc

    def parse_to_standard_format(self, data: Union[pd.DataFrame, str]) -> List[Dict[str, Any]]:
        """
        Standardizes ingested data into the Twin's expected format:
        [{'date': ..., 'description': ..., 'amount': ...}]
        """
        if isinstance(data, pd.DataFrame):
            if data.empty:
                return []

            columns = list(data.columns)
            normalized = {str(column).strip().lower(): column for column in columns}
            date_col = next(
                (column for name, column in normalized.items() if "date" in name),
                None,
            )
            description_col = next(
                (
                    column
                    for name, column in normalized.items()
                    if "date" not in name
                    and any(token in name for token in ("description", "details", "transaction", "merchant"))
                ),
                None,
            )
            amount_col = next(
                (
                    column
                    for name, column in normalized.items()
                    if any(token in name for token in ("amount", "amt", "value"))
                ),
                None,
            )

            if amount_col is not None:
                amounts = pd.to_numeric(data[amount_col], errors="coerce")
            else:
                debit_col = next(
                    (column for name, column in normalized.items() if "debit" in name or "withdraw" in name),
                    None,
                )
                credit_col = next(
                    (column for name, column in normalized.items() if "credit" in name or "deposit" in name),
                    None,
                )
                if debit_col is None and credit_col is None:
                    raise ValueError(
                        "The CSV must contain an amount column or debit/credit columns."
                    )
                debits = (
                    pd.to_numeric(data[debit_col], errors="coerce").fillna(0)
                    if debit_col is not None
                    else 0
                )
                credits = (
                    pd.to_numeric(data[credit_col], errors="coerce").fillna(0)
                    if credit_col is not None
                    else 0
                )
                amounts = credits - debits

            if description_col is None:
                excluded_columns = {date_col, amount_col}
                excluded_columns.update(
                    column
                    for name, column in normalized.items()
                    if any(token in name for token in ("debit", "credit", "withdraw", "deposit"))
                )
                description_col = next(
                    (column for column in columns if column not in excluded_columns),
                    None,
                )

            records = []
            for index, amount in amounts.items():
                if pd.isna(amount):
                    continue
                raw_date = data.at[index, date_col] if date_col is not None else None
                parsed_date = pd.to_datetime(raw_date, errors="coerce")
                transaction_date = (
                    parsed_date.date().isoformat()
                    if not pd.isna(parsed_date)
                    else date.today().isoformat()
                )
                description = (
                    str(data.at[index, description_col]).strip()
                    if description_col is not None
                    else "Transaction"
                )
                records.append(
                    {
                        "date": transaction_date,
                        "description": description or "Transaction",
                        "amount": float(amount),
                    }
                )
            return records

        if isinstance(data, str):
            currency_pattern = re.compile(
                r"\bR\s*(-?\d[\d,]*(?:\.\d{1,2})?)\b", re.IGNORECASE
            )
            decimal_pattern = re.compile(r"(?<![\w/])-?\d[\d,]*\.\d{1,2}(?!\w)")
            records = []
            for line in data.splitlines():
                line = line.strip()
                if not line:
                    continue
                matches = list(currency_pattern.finditer(line))
                if not matches:
                    matches = list(decimal_pattern.finditer(line))
                if not matches:
                    continue
                amount_text = matches[-1].group(1) if matches[-1].lastindex else matches[-1].group()
                records.append(
                    {
                        "date": date.today().isoformat(),
                        "description": line,
                        "amount": float(amount_text.replace(",", "")),
                    }
                )
            return records

        return []
