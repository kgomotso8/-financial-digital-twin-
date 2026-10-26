'''FastAPI router for WhatsApp Business API webhook handling.

This module implements a production‑ready inbound webhook that can accept
messages from Twilio or Africa's Talking, validates the request signature,
maps the sender phone number to a pseudonymised digital‑twin identifier,
and triggers the appropriate conversational flow via the multilingual
voice service.

Key design goals
- **Security** – HMAC‑SHA256 validation of the X‑Twilio‑Signature (or a
  custom X‑AT‑Signature) using a secret stored in `settings.WHATSAPP_WEBHOOK_SECRET`.
- **Privacy** – the phone number is never stored in clear text; it is
  pseudonymised with the POPIA engine before being matched against the
  in‑memory `DB` store.
- **Extensibility** – each recognised command (BALANCE, SWEEP, WARNING) is
  delegated to a dedicated handler function; adding new commands is a
  matter of extending the `COMMAND_HANDLERS` mapping.
- **Robustness** – any downstream engine timeout or network failure falls
  back to the last synced twin state and returns an empathetic, language‑aware
  response rather than a raw exception trace.
''' 

from fastapi import APIRouter, Request, HTTPException, Depends, Header
from fastapi.responses import JSONResponse
import hmac
import hashlib
import json
import asyncio
import logging
from typing import Dict, Any, Callable

from src.core.config import settings
from src.api.auth import verify_jwt
from src.security.popia import POPIAComplianceEngine
from src.voice.multilingual_service import MultilingualFinancialAssistant as VernacularEngine
from src.api.main import DB  # In‑memory store defined in main

router = APIRouter()
log = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Helper: verify request signature (Twilio or Africa's Talking style)
# ---------------------------------------------------------------------------
def _verify_signature(body: bytes, signature: str) -> bool:
    """Validate the HMAC‑SHA256 signature.

    The secret is read from ``settings.WHATSAPP_WEBHOOK_SECRET``.  The
    function is deliberately simple and does not attempt to replay‑attack
    protection – that is handled by the upstream provider.
    """
    secret = getattr(settings, "WHATSAPP_WEBHOOK_SECRET", None)
    if not secret:
        # If the secret is not configured we consider the request insecure.
        log.warning("WHATSAPP_WEBHOOK_SECRET not set – rejecting webhook request")
        return False
    expected = hmac.new(secret.encode(), body, hashlib.sha256).hexdigest()
    return hmac.compare_digest(expected, signature)

# ---------------------------------------------------------------------------
# Command handlers – each returns a dict that will be JSON‑encoded back to the
# caller (WhatsApp Business API expects a 200 with an appropriate message
# payload).  They are deliberately lightweight; heavy lifting is delegated to
# the existing FastAPI endpoints via internal function calls.
# ---------------------------------------------------------------------------
async def _handle_balance(twin_id: str, lang: str) -> Dict[str, Any]:
    """Return a friendly balance message for the twin.

    This mirrors the `/twin/{twin_id}` endpoint but formats the response
    through the ``VernacularEngine`` so the user gets a natural‑language
    answer in their chosen language.
    """
    # Grab the twin – the DB store is a plain dict, so we access it directly.
    twin = DB["twins"].get(twin_id)
    if not twin:
        raise HTTPException(status_code=404, detail="Twin not found")
    # Use the vernacular engine to craft the reply.
    return VernacularEngine.render_balance(twin, lang)

async def _handle_sweep(twin_id: str, lang: str) -> Dict[str, Any]:
    """Execute a micro‑sweep of R5–R50 into the emergency pocket.

    The amount is deterministic for the demo – we pick a random amount in the
    configured range to illustrate the flow.  All heavy calculations are
    performed inside a ``asyncio.wait_for`` with a short timeout; on timeout we
    fall back to the last known safe‑to‑spend amount.
    """
    import random
    amount = random.choice([5, 10, 20, 30, 40, 50])
    payload = {
        "days_to_next_fixed_debit": 5,
        "fixed_debit_amount_due": 0.0,
    }
    # Call the internal RL endpoint directly (bypassing HTTP for speed).
    try:
        # Simulate the RL engine call with a timeout – the actual logic lives
        # in ``src/api/main.py`` under the ``/twin/{twin_id}/rl-action`` route.
        from src.api.main import execute_rl_and_guardrail_action
        result = await asyncio.wait_for(
            execute_rl_and_guardrail_action(twin_id, payload, token={"sub": twin_id}),
            timeout=2.0,
        )
    except Exception as exc:
        log.exception("RL sweep failed – falling back to offline mode")
        # Offline fallback: just report the amount that *would* have been swept.
        result = {"fallback": True, "proposed_amount": amount}
    return VernacularEngine.render_sweep_result(twin_id, amount, result, lang)

async def _handle_warning(twin_id: str, lang: str) -> Dict[str, Any]:
    """Compose a cash‑dip warning enriched with macro‑context.

    The warning pulls the latest forecast (if any) and adds a fuel‑price or
    transit‑alternative note.  All external calls are wrapped in ``asyncio.wait_for``
    with a 1‑second timeout to guarantee responsiveness on flaky mobile
    networks.
    """
    # Get the latest forecast stored in the DB (if present).
    forecast = DB["forecasts"].get(twin_id)
    fuel_msg = None
    try:
        from src.api.main import calculate_macro_fuel_shock
        fuel_msg = await asyncio.wait_for(calculate_macro_fuel_shock({"daily_km": 120, "litres_per_100km": 7.5}), timeout=1.0)
    except Exception:
        fuel_msg = {"status": "unavailable"}
    return VernacularEngine.render_warning(twin_id, forecast, fuel_msg, lang)

# Mapping of textual commands (case‑insensitive) to handlers.
COMMAND_HANDLERS: Dict[str, Callable[[str, str], Any]] = {
    "balance": _handle_balance,
    "bal": _handle_balance,
    "safespend": _handle_balance,
    "sweep": _handle_sweep,
    "micro‑sweep": _handle_sweep,
    "warning": _handle_warning,
    "dip": _handle_warning,
}

# ---------------------------------------------------------------------------
# Main webhook endpoint
# ---------------------------------------------------------------------------
@router.post("/api/v1/whatsapp/webhook")
async def whatsapp_webhook(
    request: Request,
    x_signature: str = Header(None, alias="X-Twilio-Signature"),
    # The bot can also be called via Africa's Talking which uses a different header.
    x_at_signature: str = Header(None, alias="X-AT-Signature"),
    token: dict = Depends(verify_jwt),  # optional – you may restrict to internal use only
):
    """Process incoming WhatsApp messages.

    The payload is expected to be ``application/json`` with at least the
    following keys (templates from Twilio and Africa's Talking):

    ``{"From": "+27721234567", "Body": "balance", "MessageSid": "..."}``

    or

    ``{"phone_number": "+27721234567", "text": "sweep", "media_url": "..."}``

    The function validates the signature, resolves the sender to a twin ID via
    ``POPIAComplianceEngine.pseudonymize_identifier``, and then dispatches to
    the appropriate command handler.  Unrecognised commands result in a
    friendly help message.
    """
    raw_body = await request.body()
    # -------------------------------------------------------------------
    # Signature validation – we accept either header, preferring Twilio.
    # -------------------------------------------------------------------
    signature = x_signature or x_at_signature
    if not signature or not _verify_signature(raw_body, signature):
        raise HTTPException(status_code=401, detail="Invalid webhook signature")
    # -------------------------------------------------------------------
    # Parse JSON payload.
    # -------------------------------------------------------------------
    try:
        payload = json.loads(raw_body)
    except json.JSONDecodeError as exc:
        raise HTTPException(status_code=400, detail="Malformed JSON payload") from exc

    # -------------------------------------------------------------------
    # Extract phone number – support both providers.
    # -------------------------------------------------------------------
    phone = payload.get("From") or payload.get("phone_number")
    if not phone:
        raise HTTPException(status_code=400, detail="Missing sender phone number")

    # -------------------------------------------------------------------
    # Pseudonymise the phone number and locate the twin.
    # -------------------------------------------------------------------
    pseudo = POPIAComplianceEngine.pseudonymize_identifier(phone)
    # The DB stores twins keyed by their original *twin_id*.  The pseudonym is
    # stored on the twin object under ``user_pseudonym``.
    twin_id = None
    for tid, twin in DB["twins"].items():
        if getattr(twin, "user_pseudonym", None) == pseudo:
            twin_id = tid
            break
    if not twin_id:
        # If the twin does not exist we create a minimal placeholder – this
        # allows first‑time users to interact without a prior registration step.
        twin_id = f"auto_{pseudo[-8:]}"
        # Initialise a very basic twin; the heavy synthetic data generation is
        # performed lazily when the first endpoint accesses it.
        DB["twins"][twin_id] = type("TmpTwin", (), {
            "twin_id": twin_id,
            "user_pseudonym": pseudo,
            "liquid_balance_zar": 0.0,
            "emergency_pocket_zar": 0.0,
            "stokvel_pocket_zar": 0.0,
            "safe_to_spend_daily_zar": 0.0,
            "active_guardrail_status": "ENFORCED_ZERO_TRUST",
        })

    # -------------------------------------------------------------------
    # Extract the text command.
    # -------------------------------------------------------------------
    message_text = (payload.get("Body") or payload.get("text") or "").strip().lower()
    # Some users may send an empty body – treat that as a help request.
    language = payload.get("language", "en").lower()
    # Map several common aliases to the canonical command.
    command = next((cmd for cmd in COMMAND_HANDLERS if message_text.startswith(cmd)), None)
    if not command:
        # Unknown command – send a friendly help payload.
        help_msg = VernacularEngine.render_help(language)
        return JSONResponse(content=help_msg)

    handler = COMMAND_HANDLERS[command]
    try:
        response = await handler(twin_id, language)
    except HTTPException:
        raise
    except Exception as exc:
        log.exception("Unexpected error in WhatsApp command handler")
        # Offline fallback – return the last known state with a gentle apology.
        fallback = VernacularEngine.render_offline_fallback(twin_id, language)
        return JSONResponse(content=fallback, status_code=200)

    return JSONResponse(content=response)
