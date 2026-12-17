KGRINXT Financial Digital Twin V2

A clean, independent rebuild using HTML5/CSS3/vanilla JavaScript and Python FastAPI.

## Run locally

1. Create and activate a virtual environment.
2. `pip install -r requirements.txt`
3. `uvicorn app.main:app --reload`
4. Open http://127.0.0.1:8000
5. Run `pytest` for automated tests.

## MVP scope

Manual financial inputs, deterministic day-by-day cash-flow projection, reserve-floor warning and transparent safe-to-spend estimate. No bank connection, payments, investment recommendations or persistent storage.

This is an MVP foundation, not a production financial service. Forecasts depend on user assumptions and do not guarantee future balances. Before a real-user pilot, add authentication, tenant isolation, encrypted storage, retention/deletion controls, rate limiting, security headers, monitoring, a privacy impact assessment and specialist South African regulatory review.

Principles: financial arithmetic is deterministic and tested; no LLM invents balances; no live financial actions without explicit consent and appropriate regulated design.