# KGRINXT Financial Digital Twin

## Presentation

### 1. Problem statement

People whose income changes from day to day—such as gig drivers, informal
workers, and other variable-income earners—often have to make spending and
saving decisions without a reliable view of what is safe after upcoming bills.
Traditional banking tools usually show balances and completed transactions,
while financial advice can be difficult to access at the moment a decision is
being made.

This creates a practical gap: users need understandable, timely decision
support that accounts for cash-flow uncertainty, upcoming obligations, and
their own reported circumstances—not just a static account balance.

### 2. Application objective

KGRINXT is a South African financial digital-twin prototype intended to help
users:

- Understand current liquidity and a projected cash-flow range.
- Notice possible shortfalls and upcoming financial pressure.
- Compare a sample grocery basket and examine receipt spending.
- Explore selected South African tax, credit, matrimonial, and estate-planning
  scenarios.
- Receive multilingual, plain-language financial guidance.
- See how self-reported wellbeing context may suggest extra caution before a
  discretionary financial decision.
- Test savings recommendations against explicit minimum-balance and sweep
  limits.

It is a decision-support and demonstration application, not a bank, a licensed
financial adviser, a medical assessment, or a payment processor.

### 3. Who it is for

- Gig workers and other people with irregular earnings.
- Community organisations and financial-inclusion programmes exploring
  accessible financial tools.
- Advisors and developers demonstrating cash-flow and fiduciary workflows.
- Product teams evaluating explainable, safety-constrained decision support.

### 4. Main application capabilities

#### Liquidity and cash-flow workspace

- Shows the twin's demo liquid balance, emergency pocket, and daily
  safe-to-spend estimate.
- Creates a 30-day cash-flow forecast with downside, median, and upside
  trajectories.
- Flags a forecast cash dip when the model predicts one.
- Visualises example inflows, expenses, and savings allocations.
- Runs a deterministic sweep evaluation that caps the proposed sweep and
  protects the configured minimum cash buffer.

#### Spending and grocery tools

- Compares a predefined sample basket across the project's sample retailers.
- Analyses pasted till-slip text into estimated needs and wants.
- Accepts CSV, PDF, and image uploads for transaction extraction.
- Normalises common transaction CSV columns and supports debit/credit pairs.
- Uses OCR for images when the separately installed Tesseract executable is
  available.

#### Three-brain decision-support model

1. **Left brain — financial logic:** forecasts liquidity, upcoming obligations,
   and a conservative sweep ceiling.
2. **Right brain — transaction patterns:** groups synthetic transaction
   features into behavioural archetypes and checks for unusual patterns.
3. **Third brain — KNN wellbeing patterns:** compares a voluntary check-in
   (sleep, energy, stress, mood, time, and day) with transparent synthetic
   prototypes and returns a low, moderate, or high decision-pressure band.
4. **Naïve model — central bridge:** brings left, right, and third-brain risk
   signals together, keeps a short history of risk summaries, and provides one
   combined decision-pressure state to the executive decision logic.

Raw wellbeing answers are used for the current assessment and are not written
to persistent twin memory. A high-pressure result can pause an optional demo
sweep; moderate pressure can reduce it. Neither the KNN nor the bridge can
override the deterministic financial guardrails.

#### South African planning and statutory demonstrations

The statutory workspace exposes the project's calculators for:

- Two-Pot retirement-system scenarios.
- Section 11F retirement-contribution deductions.
- Section 12T tax-free savings contribution limits.
- NCA affordability scenarios.
- Matrimonial accrual and a Section 21 insolvency illustration.
- A draft estate-planning will text and estate-value estimate.

Outputs are scenario estimates and educational prompts. They are not SARS
assessments, legal opinions, or executed legal documents.

#### Security, privacy, and document tools

- Requires administrator credentials configured in a local `.env` file before
  the Streamlit dashboard can be opened.
- Provides a JWT-protected REST API with sign-up and sign-in routes.
- Pseudonymises displayed twin identifiers using the project's HMAC helper.
- Offers a twin-memory deletion action and a deletion receipt.
- Generates a sample PDF Record of Advice and provides a per-twin download
  vault.

The demo's storage is local to the running installation unless it is
deliberately deployed with a separate, configured storage service. The
prototype is not independently certified as POPIA-compliant or cloud-hosted in
South Africa.

### 5. How a user journey works

1. An administrator configures credentials and signs in.
2. The dashboard starts a new twin with clearly identifiable demo financial
   values and synthetic transaction history.
3. The user reviews current liquidity and the forecast range.
4. The user optionally completes the wellbeing check-in.
5. Left, right, and third-brain signals pass through the naïve bridge.
6. The executive layer explains the risk summary and presents an advisory
   recommendation.
7. The deterministic guardrail checks any proposed sweep before it can be
   described as approved. The demo does not transfer money.
8. The user can run statutory examples, upload a statement for extraction, or
   generate and download a sample PDF.

### 6. What makes it different from traditional applications

| Capability | Typical banking application | KGRINXT prototype |
|---|---|---|
| Account information | Primarily balances and completed transactions | Adds demo cash-flow forecasts and an estimated safe-to-spend view |
| Financial guidance | Often generic, product-oriented, or separate from the account view | Combines liquidity, transaction-pattern, and optional wellbeing signals |
| Decision process | Usually hidden from the user | Shows brain signals, risk summaries, and a decision explanation |
| Variable income | May require the user to interpret activity manually | Designed around synthetic irregular-income histories and projected cash dips |
| Safety limits | Product and account controls | Demonstrates explicit sweep ceilings and a protected minimum-balance rule |
| Local context | Depends on the provider's market | Includes South African statutory scenario calculators and vernacular messaging |
| Transactions | Connects to real accounts and can execute payments | No live bank connection and no real payment execution |

The distinction is the combination of prediction, behavioural context, and
explicitly constrained recommendations—not a claim that the prototype replaces
a bank or professional advisor.

### 7. Objectives and how to evaluate them

The objectives below are evaluation targets, not performance claims already
validated by this demo:

- **Earlier liquidity warnings:** measure forecast error and how often actual
  balances fall below forecast downside bands.
- **Safer recommendations:** verify every proposed sweep respects the
  configured sweep percentage and minimum liquidity floor.
- **Useful wellbeing context:** evaluate whether users understand the
  recommendation and whether KNN outputs are stable and helpful across
  appropriately consented, representative data.
- **Accessible explanations:** test task completion and comprehension across
  supported languages and literacy levels.
- **Reliable document intake:** measure extraction accuracy across
  representative, consented CSV/PDF/receipt samples.
- **Privacy by design:** verify the complete data inventory, retention,
  deletion, access control, and deployment-region controls before production.

The KNN is currently fitted to synthetic prototype examples. Its score is not a
clinically or financially validated probability and should not be interpreted
as a diagnosis or an assertion about a person's behaviour.

### 8. Architecture at a glance

```text
Streamlit dashboard ───────┐
                           ├──> Executive decision layer
REST API ──────────────────┘       │
                                   ├── Left brain: liquidity and forecast
                                   ├── Right brain: transaction patterns
                                   ├── Third brain: KNN wellbeing patterns
                                   └── Naïve bridge: shared risk snapshot
                                                │
                                                v
                                Deterministic sweep safety guardrails
                                                │
                                                v
                                Explanation / advisory output (no payment)
```

The application uses Python, Streamlit, FastAPI, Pydantic, pandas, scikit-learn,
PyTorch, TinyDB, and SQLite. These are local prototype components; deployment
and external integrations need separate configuration and operational review.

### 9. Demonstration and verification

Install the declared dependencies, configure `.env` from `.env.example`, then:

```powershell
python -m streamlit run frontend/app.py
```

Run the command-line demonstration and automated tests:

```powershell
python demo.py
python -m pytest -q
```

The test suite covers API authentication, cognitive decisions, the KNN
wellbeing classifier, the naïve bridge, document extraction, financial
guardrails, statutory calculators, and the Streamlit entry point.

### 10. Limitations and responsible next steps

- The default dashboard balance and transaction history are demonstration
  data; there is no bank-feed integration.
- The KNN's example labels are synthetic and need independent validation
  before any consequential use.
- Some price, macroeconomic, and behavioral context is illustrative or
  simulated; verify source freshness before relying on it.
- Image OCR requires an operating-system Tesseract installation in addition to
  Python packages.
- The project does not execute payments, create a legally valid will, provide
  personalised regulated advice, or certify statutory compliance.
- Before deployment: conduct privacy and security reviews, obtain appropriate
  user consent, validate models with representative data, add monitoring and
  retention controls, and connect only to authorized, verified financial data
  providers.
