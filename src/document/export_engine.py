# src/document/export_engine.py
"""Simple export utilities for converting a pandas DataFrame (or plain text)
into PDF or Word (DOCX) files. The functions also persist generated documents
using a TinyDB catalog (see ``src/document/persistence.py``).
"""

from typing import Union
import pandas as pd
from fpdf import FPDF
from docx import Document
from pathlib import Path

# Persistence helper – records generated files for later retrieval.
from .persistence import add_document


def _ensure_dataframe(data: Union[pd.DataFrame, str]) -> pd.DataFrame:
    """Convert *data* to a DataFrame.

    If *data* is already a DataFrame it is returned unchanged.  If a string is
    supplied we treat it as CSV‑style text (first line optional header).
    """
    if isinstance(data, pd.DataFrame):
        return data
    rows = [line.strip() for line in data.splitlines() if line.strip()]
    if not rows:
        raise ValueError("No data to export")
    header = rows[0].split(",") if "," in rows[0] else None
    records = [r.split(",") for r in rows[1:]] if header else []
    return pd.DataFrame(records, columns=header) if header else pd.DataFrame(rows)


def export_to_pdf(data: Union[pd.DataFrame, str], out_path: str) -> str:
    """Write *data* to a one‑page PDF table and record it.

    Returns the absolute path of the generated PDF.
    """
    df = _ensure_dataframe(data)
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", size=10)
    col_width = pdf.w / (len(df.columns) + 1)
    # Header
    for col in df.columns:
        pdf.cell(col_width, 8, txt=str(col), border=1)
    pdf.ln()
    # Rows
    for _, row in df.iterrows():
        for item in row:
            pdf.cell(col_width, 8, txt=str(item), border=1)
        pdf.ln()
    out_file = Path(out_path).expanduser().resolve()
    pdf.output(str(out_file))
    add_document(str(out_file), "pdf")
    return str(out_file)


def export_to_word(data: Union[pd.DataFrame, str], out_path: str) -> str:
    """Write *data* to a Word ``.docx`` document and record it.
    Returns the absolute file path.
    """
    df = _ensure_dataframe(data)
    doc = Document()
    table = doc.add_table(rows=1, cols=len(df.columns))
    hdr_cells = table.rows[0].cells
    for i, col in enumerate(df.columns):
        hdr_cells[i].text = str(col)
    for _, row in df.iterrows():
        row_cells = table.add_row().cells
        for i, item in enumerate(row):
            row_cells[i].text = str(item)
    out_file = Path(out_path).expanduser().resolve()
    doc.save(str(out_file))
    add_document(str(out_file), "docx")
    return str(out_file)

# End of export_engine.py
