# src/brain/memory_store.py
"""Episodic memory store for the financial digital twin.

This implementation now uses a lightweight SQLite database (via the helper
module `src/brain/sql_memory.py`) for persistence across Streamlit sessions
instead of relying on `st.session_state` JSON files.  The original JSON
fallback remains for first‑time twins.
"""

import os
import json
from datetime import datetime
from typing import Dict, Any, List, Optional
from pathlib import Path

# Helper functions for SQLite persistence
from .sql_memory import delete as db_delete, load as db_load, save as db_save


class EpisodicMemoryStore:
    """Persist user‑twin data (profile, conversation, documents, etc.)."""

    def __init__(self, storage_dir: Optional[str] = None):
        if storage_dir is None:
            storage_dir = os.path.join(
                str(Path(__file__).resolve().parent.parent.parent), "data", "memory"
            )
        self.storage_dir = storage_dir
        os.makedirs(self.storage_dir, exist_ok=True)

    def _get_user_file_path(self, twin_id: str) -> str:
        # Legacy JSON fallback path – kept for compatibility
        safe_id = "".join(c for c in twin_id if c.isalnum() or c in ("_", "-"))
        return os.path.join(self.storage_dir, f"{safe_id}_memory.json")

    # ---------------------------------------------------------------------
    # Persistence API – now delegates to SQLite helper
    # ---------------------------------------------------------------------
    def load_memory(self, twin_id: str) -> Dict[str, Any]:
        """Load a twin's memory from SQLite; if missing, create a default record.
        """
        mem = db_load(twin_id)
        if mem:
            return mem
        # --- JSON fallback (first‑time twin) --------------------------------
        default_mem = {
            "twin_id": twin_id,
            "created_at": datetime.now().isoformat(),
            "last_active_at": datetime.now().isoformat(),
            "profile": {
                "preferred_name": "Driver Sipho",
                "occupation": "E-Hailing Gig Driver (Uber / Bolt)",
                "vehicle": "Toyota Corolla Quest (2022)",
                "dependents": 2,
                "marital_regime": "ANC_WITH_ACCRUAL",
                "preferred_language": "English",
            },
            "conversation_history": [],
            "uploaded_documents": [],
            "action_milestones": [],
            "financial_reminders": [
                {"description": "Vehicle Lease / Tracking Debit Order", "day_of_month": 25, "amount_zar": 3250.0},
                {"description": "Municipal Electricity Prepaid Top-up", "day_of_month": 1, "amount_zar": 600.0},
            ],
        }
        db_save(twin_id, default_mem)
        return default_mem

    def save_memory(self, twin_id: str, memory_data: Dict[str, Any]) -> None:
        """Persist the supplied memory dictionary to SQLite.
        """
        memory_data["last_active_at"] = datetime.now().isoformat()
        db_save(twin_id, memory_data)

    def delete_memory(self, twin_id: str) -> bool:
        """Delete a twin's persisted memory record."""
        return db_delete(twin_id)

    # ---------------------------------------------------------------------
    # Interaction helpers (still operate on the SQLite‑backed store)
    # ---------------------------------------------------------------------
    def add_interaction(
        self, twin_id: str, role: str, content: str, language: str = "English"
    ) -> None:
        mem = self.load_memory(twin_id)
        mem["conversation_history"].append(
            {
                "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "role": role,
                "content": content,
                "language": language,
            }
        )
        # keep only the latest 50 entries
        if len(mem["conversation_history"]) > 50:
            mem["conversation_history"] = mem["conversation_history"][-50:]
        self.save_memory(twin_id, mem)

    def add_uploaded_doc(
        self, twin_id: str, doc_name: str, doc_type: str, analysis_summary: str
    ) -> None:
        mem = self.load_memory(twin_id)
        mem["uploaded_documents"].append(
            {
                "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "file_name": doc_name,
                "doc_type": doc_type,
                "summary": analysis_summary,
            }
        )
        self.save_memory(twin_id, mem)

    # ---------------------------------------------------------------------
    # Greeting helper (unchanged – uses current time only)
    # ---------------------------------------------------------------------
    @classmethod
    def get_time_aware_greeting(
        cls, preferred_name: str, language: str = "English"
    ) -> Dict[str, str]:
        """Return a period‑aware greeting dict for the UI.
        """
        now = datetime.now()
        hour = now.hour
        time_str = now.strftime("%A, %d %B %Y - %H:%M")
        if 5 <= hour < 12:
            period = "morning"
        elif 12 <= hour < 17:
            period = "afternoon"
        elif 17 <= hour < 22:
            period = "evening"
        else:
            period = "night"
        greetings = {
            "English": {
                "morning": f"Good morning, {preferred_name}.",
                "afternoon": f"Good afternoon, {preferred_name}.",
                "evening": f"Good evening, {preferred_name}.",
                "night": f"Good night, {preferred_name}.",
            },
            "isiZulu": {
                "morning": f"Sawubona ekuseni, {preferred_name}.",
                "afternoon": f"Sawubona ntambama, {preferred_name}.",
                "evening": f"Sawubona kusihlwa, {preferred_name}.",
                "night": f"Lala kahle, {preferred_name}.",
            },
            "Sesotho": {
                "morning": f"Dumela hoseng, {preferred_name}.",
                "afternoon": f"Dumela motsheare, {preferred_name}.",
                "evening": f"Dumela mantsiboya, {preferred_name}.",
                "night": f"Robala hantle, {preferred_name}.",
            },
            "Afrikaans": {
                "morning": f"Goeiemôre, {preferred_name}.",
                "afternoon": f"Goeiemiddag, {preferred_name}.",
                "evening": f"Goeienaand, {preferred_name}.",
                "night": f"Goeienag, {preferred_name}.",
            },
        }
        lang_greetings = greetings.get(language, greetings["English"])
        salutation = lang_greetings.get(period, f"Welcome, {preferred_name}.")
        time_prompts = {
            "English": f"Current Time (SAST): {time_str}. How can your Digital Twin assist your finances right now?",
            "isiZulu": f"Isikhathi samanje (SAST): {time_str}. I-Digital Twin yakho ingakusiza kanjani manje?",
            "Sesotho": f"Nako ya hajwale (SAST): {time_str}. Digital Twin ya hao e ka o thusa jwang hona jwale?",
            "Afrikaans": f"Huidige tyd (SAST): {time_str}. Hoe kan jou Digitale Tweeling jou finansies tans bystaan?",
        }
        return {
            "period": period,
            "salutation": salutation,
            "time_str": time_str,
            "prompt": time_prompts.get(language, time_prompts["English"]),
        }
