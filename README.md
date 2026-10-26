# KGRINXT Financial Digital Twin

A Streamlit and FastAPI prototype for exploring cash-flow planning, financial guardrails, and the influence of personal wellbeing patterns on optional financial decisions. It is designed around South African gig workers and people with irregular income.

## What it does

- Forecasts cash flow from transaction history and presents a 30-day trajectory.
- Ingests supported transaction documents and creates downloadable advice reports.
- Provides financial-planning, statutory-calculation, debt, grocery-comparison, and multilingual-assistant demonstrations.
- Applies deterministic rules to proposed micro-sweeps, including balance buffers, upcoming debits, and confirmation thresholds.
- Uses a KNN-based third-brain classifier to compare a voluntary check-in (sleep, energy, stress, mood, time, and day) with synthetic reference profiles.
- Combines left-brain financial signals, right-brain context, and third-brain behavioral risk through the naïve model. The naïve model is the integration bridge; it provides risk context to recommendations, while deterministic guardrails remain authoritative.
- Exposes API routes for authentication, cognitive decisions, financial safeguards, and optional wellbeing check-ins.

The wellness classifier is a demonstration, not a clinical assessment or a financially validated predictor. Its synthetic profiles and risk score must not be interpreted as a diagnosis or calibrated probability. A wellness signal can inform a recommendation but does not authorize or execute a transaction.

## Quick start

Use Python 3.10 or newer. From the repository root:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Edit `.env` and set a unique `ADMIN_USER` and strong `ADMIN_PASS`. The dashboard will not use default administrator credentials.

## Deploy on Streamlit Community Cloud

1. Create an app from this repository, select the `main` branch, and set the main file to `frontend/app.py`.
2. In the app's **Settings → Secrets**, add credentials in TOML format:

   ```toml
   ADMIN_USER = "your-admin-name"
   ADMIN_PASS = "use-a-long-unique-password"
   ```

3. Save the secrets and deploy or reboot the app. Use those values on the dashboard login screen.

Keep `.streamlit/secrets.toml` and `.env` local; neither should be committed. Local runs continue to read `ADMIN_USER` and `ADMIN_PASS` from `.env`.

### Streamlit dashboard

```powershell
python -m streamlit run frontend/app.py
```

### REST API

```powershell
python -m uvicorn src.api.main:app --reload --port 8000
```

Open `http://localhost:8000/docs` for the API schema.

### Demo and tests

```powershell
python demo.py
python -m pytest -q
```

## Architecture

```text
Transaction history ──> Left brain (financial patterns) ─┐
Web/context signals ───> Right brain (context/risk) ─────┼─> Naïve model bridge
Optional check-in ─────> Third brain (KNN profile match) ┘          │
                                                                    v
                                                   Recommendations and risk context
                                                                    │
                                                                    v
                                              Deterministic financial guardrails
```

The naïve model is the central link that combines brain signals. The financial safety layer independently constrains proposed actions; model output cannot override its rules.

## Scope and limitations

This is a local prototype using synthetic/demo data. It does not connect to a live bank, execute payments, or provide regulated financial, tax, legal, or medical advice. External integrations and OCR may require separate credentials or system software. Review the code and configure secure deployment controls before exposing the API or dashboard to a network.

See [PRESENTATION.md](./PRESENTATION.md) for the problem statement, objectives, user journey, system comparison, evaluation approach, and demo script.
