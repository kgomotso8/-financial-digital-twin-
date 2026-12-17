from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, ConfigDict, Field
from app.forecast import CashEvent, build_forecast

ROOT = Path(__file__).resolve().parent.parent
FRONTEND = ROOT / "frontend"
app = FastAPI(title="KGRINXT Financial Digital Twin API", version="2.0.0", description="Explainable cash-flow projection. Prototype only; no bank connection.")

class IncomeEventInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    day: int = Field(ge=1, le=60)
    amount: float = Field(gt=0, le=100_000_000)
    label: str = Field(default="Expected income", min_length=1, max_length=60)

class ForecastRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    current_balance: float = Field(ge=0, le=100_000_000)
    daily_spending: float = Field(ge=0, le=1_000_000)
    reserve_floor: float = Field(default=0, ge=0, le=100_000_000)
    days: int = Field(default=30, ge=1, le=60)
    income_events: list[IncomeEventInput] = Field(default_factory=list, max_length=100)

@app.get("/api/v1/health")
def health():
    return {"status":"ok", "service":"kgrinxt-financial-digital-twin", "version":"2.0.0"}

@app.post("/api/v1/forecast")
def forecast(payload: ForecastRequest):
    if any(event.day > payload.days for event in payload.income_events):
        raise HTTPException(status_code=422, detail="Income event day must fall within the forecast period.")
    events = [CashEvent(day=e.day, amount=e.amount, label=e.label) for e in payload.income_events]
    return build_forecast(payload.current_balance, payload.daily_spending, payload.reserve_floor, payload.days, events)

if FRONTEND.exists():
    app.mount("/", StaticFiles(directory=str(FRONTEND), html=True), name="frontend")
