from dataclasses import dataclass
from typing import Iterable

@dataclass(frozen=True)
class CashEvent:
    day: int
    amount: float
    label: str = "Expected income"

def build_forecast(current_balance: float, daily_spending: float, reserve_floor: float, days: int, income_events: Iterable[CashEvent]) -> dict:
    """Deterministic end-of-day projection. Inputs are assumptions, not bank data."""
    amounts: dict[int, float] = {}
    labels: dict[int, list[str]] = {}
    for event in income_events:
        amounts[event.day] = amounts.get(event.day, 0.0) + event.amount
        labels.setdefault(event.day, []).append(event.label)
    balance = round(current_balance, 2)
    points = []
    first_breach = None
    for day in range(1, days + 1):
        income = amounts.get(day, 0.0)
        balance = round(balance - daily_spending + income, 2)
        if balance < reserve_floor and first_breach is None:
            first_breach = day
        points.append({"day": day, "balance": balance, "income": round(income, 2), "spending": round(daily_spending, 2), "events": labels.get(day, [])})
    lowest = min(points, key=lambda p: p["balance"])
    total_income = round(sum(amounts.values()), 2)
    total_spending = round(daily_spending * days, 2)
    safe_daily = round(max(0.0, (current_balance + total_income - total_spending - reserve_floor) / days), 2)
    return {"currency":"ZAR", "days":days, "starting_balance":round(current_balance,2), "ending_balance":points[-1]["balance"], "lowest_balance":lowest["balance"], "lowest_balance_day":lowest["day"], "reserve_floor":round(reserve_floor,2), "first_reserve_breach_day":first_breach, "reserve_status":"below_reserve" if first_breach is not None else "within_reserve", "total_expected_income":total_income, "projected_spending":total_spending, "safe_to_spend_daily_estimate":safe_daily, "points":points, "assumptions":["Daily spending is constant throughout the projection.","Expected income is added on its specified day.","Unlisted fees, emergencies, interest, taxes and price changes are not modelled.","This estimate is not a guarantee or personalised financial advice."]}
