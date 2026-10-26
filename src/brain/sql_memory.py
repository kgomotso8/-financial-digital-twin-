import sqlite3
import json
from pathlib import Path
from typing import Optional, Dict, Any

# Directory for SQLite DB file. Placed under the project root's data folder.
_DB_PATH = Path(__file__).resolve().parents[2] / "data" / "memory.db"
_DB_PATH.parent.mkdir(parents=True, exist_ok=True)

def _get_connection() -> sqlite3.Connection:
    """Return a SQLite connection with a simple key‑value table.
    The table `memory` stores one row per twin_id with the JSON-serialized
    memory dictionary.
    """
    conn = sqlite3.connect(str(_DB_PATH))
    conn.execute(
        """CREATE TABLE IF NOT EXISTS memory (
                twin_id TEXT PRIMARY KEY,
                payload TEXT NOT NULL
            )"""
    )
    return conn

def load(twin_id: str) -> Optional[Dict[str, Any]]:
    """Load the memory dictionary for *twin_id*.
    Returns ``None`` if the twin is not yet stored.
    """
    conn = _get_connection()
    cur = conn.execute("SELECT payload FROM memory WHERE twin_id = ?", (twin_id,))
    row = cur.fetchone()
    conn.close()
    if row:
        try:
            return json.loads(row[0])
        except json.JSONDecodeError:
            return None
    return None

def save(twin_id: str, data: Dict[str, Any]) -> None:
    """Insert or replace the memory record for *twin_id*.
    ``data`` is JSON‑serialisable.
    """
    payload = json.dumps(data)
    conn = _get_connection()
    conn.execute(
        "INSERT OR REPLACE INTO memory (twin_id, payload) VALUES (?, ?)",
        (twin_id, payload),
    )
    conn.commit()
    conn.close()

def delete(twin_id: str) -> bool:
    """Delete a twin's persisted memory and report whether a record existed."""
    conn = _get_connection()
    cursor = conn.execute("DELETE FROM memory WHERE twin_id = ?", (twin_id,))
    conn.commit()
    deleted = cursor.rowcount > 0
    conn.close()
    return deleted
