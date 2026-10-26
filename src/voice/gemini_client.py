import os
import json
import requests
from dotenv import load_dotenv

# Load environment variables from .env in the project root
load_dotenv()

GEMINI_ENDPOINT = (
    "https://generativelanguage.googleapis.com/v1beta/models/"
    "gemini-flash-latest:generateContent"
)

def call_gemini(prompt: str) -> str:
    """Send *prompt* to Google Gemini Flash model and return the generated text.

    The function expects the API key to be present in the environment variable
    ``GEMINI_API_KEY`` (populated from the project's ``.env`` file).  A
    ``RuntimeError`` is raised if the key is missing or the request fails.
    """
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError("GEMINI_API_KEY not set in environment (.env)")

    headers = {
        "Content-Type": "application/json",
        "X-goog-api-key": api_key,
    }

    payload = {
        "contents": [
            {
                "parts": [
                    {"text": prompt}
                ]
            }
        ]
    }

    response = requests.post(GEMINI_ENDPOINT, headers=headers, json=payload, timeout=15)
    response.raise_for_status()
    data = response.json()
    try:
        return data["candidates"][0]["content"]["parts"][0]["text"]
    except (KeyError, IndexError) as exc:
        raise RuntimeError(f"Unexpected Gemini response format: {data}") from exc
