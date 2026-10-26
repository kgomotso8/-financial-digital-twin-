# src/document/persistence.py
"""Lightweight persistence for generated documents.

We use TinyDB (a pure‑Python JSON document store) to keep a small catalog of
generated PDFs and Word files so that the application can list them across
sessions.  The DB file is stored inside the project directory under
`data/documents.json` – this keeps everything self‑contained and works on
Windows without additional setup.
"""

from pathlib import Path
from tinydb import TinyDB, Query
from dataclasses import dataclass, asdict
from typing import List

# Ensure the data directory exists
DATA_DIR = Path(__file__).resolve().parent.parent / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)
DB_PATH = DATA_DIR / "documents.json"

db = TinyDB(DB_PATH)
Doc = Query()

@dataclass
class DocumentRecord:
    path: str            # absolute path to the file
    type: str            # "pdf" or "docx"
    created_at: str      # ISO timestamp

def add_document(file_path: str, doc_type: str) -> None:
    """Add a document entry to the TinyDB.

    Args:
        file_path: Absolute path of the generated file.
        doc_type: Either "pdf" or "docx".
    """
    record = DocumentRecord(
        path=str(Path(file_path).resolve()),
        type=doc_type,
        created_at=__import__("datetime").datetime.now().isoformat()
    )
    # Avoid duplicate entries – replace if same path exists
    existing = db.search(Doc.path == record.path)
    if existing:
        db.update(asdict(record), Doc.path == record.path)
    else:
        db.insert(asdict(record))

def list_documents() -> List[DocumentRecord]:
    """Return all stored document records as a list of :class:`DocumentRecord`."""
    return [DocumentRecord(**doc) for doc in db.all()]

def clear_documents() -> None:
    """Delete all stored records – useful for testing or resetting the app."""
    db.truncate()

# End of persistence.py
