# i18n helper for the Financial Digital Twin

import json
import os
from pathlib import Path
from typing import Dict

# Load translation catalog (JSON) located next to this module
_CATALOG_PATH = Path(__file__).with_name("locales.json")

if _CATALOG_PATH.is_file():
    with open(_CATALOG_PATH, "r", encoding="utf-8") as f:
        _CATALOG: Dict[str, Dict[str, str]] = json.load(f)
else:
    # Fallback empty catalog – will raise KeyError if used
    _CATALOG = {}

SUPPORTED_LANGS = ["en", "af", "st", "zu"]  # English, Afrikaans, Sesotho, isiZulu

def get_translation(key: str, lang: str = "en") -> str:
    """Return the translated string for *key* in *lang*.

    - If *lang* is not supported, falls back to English.
    - If the *key* is missing, raises a ``KeyError`` which the caller can catch
      and replace with a safe default (usually the English string).
    """
    if lang not in SUPPORTED_LANGS:
        lang = "en"
    try:
        return _CATALOG[key][lang]
    except KeyError:
        # Attempt English fallback before error
        try:
            return _CATALOG[key]["en"]
        except Exception:
            raise KeyError(f"Missing translation for key '{key}'.")
