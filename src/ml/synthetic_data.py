import random
from datetime import datetime, timedelta
from decimal import Decimal
from typing import List, Dict
import pandas as pd
import numpy as np

def generate_south_african_gig_history(
    twin_id: str,
    days: int = 90,
    base_balance: float = 850.0,
    seed: int = 42
) -> pd.DataFrame:
    """
    Generates a realistic 90-day transaction history for a South African e-hailing/gig worker.
    Models weekly platform payouts (Uber/Bolt), daily cash fares, fuel spikes, vehicle rental,
    and mid-month liquidity dips.
    """
    random.seed(seed)
    np.random.seed(seed)

    records = []
    current_date = datetime.now() - timedelta(days=days)
    balance = base_balance

    for day_idx in range(days):
        day_date = current_date + timedelta(days=day_idx)
        is_monday = day_date.weekday() == 0
        is_weekend = day_date.weekday() in (4, 5, 6)
        day_of_month = day_date.day

        # 1. Weekly Platform Payout (Uber/Bolt) on Monday
        if is_monday:
            payout = round(random.uniform(1800.0, 3400.0), 2)
            balance += payout
            records.append({
                "twin_id": twin_id,
                "timestamp": day_date.replace(hour=8, minute=15),
                "amount_zar": payout,
                "category": "gig_platform_payout",
                "counterparty": "UBER_BOLT_SETTLEMENT",
                "running_balance_zar": round(balance, 2)
            })

        # 2. Daily Cash Fares / Direct Trips
        daily_fares = round(random.uniform(120.0, 380.0) if is_weekend else random.uniform(80.0, 240.0), 2)
        balance += daily_fares
        records.append({
            "twin_id": twin_id,
            "timestamp": day_date.replace(hour=18, minute=30),
            "amount_zar": daily_fares,
            "category": "cash_fare_intake",
            "counterparty": "CASH_DIRECT_PASSENGERS",
            "running_balance_zar": round(balance, 2)
        })

        # 3. Fuel Expenses (Every 1-2 days)
        if random.random() > 0.35:
            fuel_cost = round(random.uniform(180.0, 350.0), 2)
            balance = max(50.0, balance - fuel_cost)
            records.append({
                "twin_id": twin_id,
                "timestamp": day_date.replace(hour=14, minute=10),
                "amount_zar": -fuel_cost,
                "category": "fuel_expense",
                "counterparty": "ENGEN_CALTEX_PETROL",
                "running_balance_zar": round(balance, 2)
            })

        # 4. Weekly Vehicle Lease / Maintenance Debit (Thursdays)
        if day_date.weekday() == 3:
            lease_debit = round(random.uniform(650.0, 950.0), 2)
            balance = max(20.0, balance - lease_debit)
            records.append({
                "twin_id": twin_id,
                "timestamp": day_date.replace(hour=5, minute=0),
                "amount_zar": -lease_debit,
                "category": "vehicle_rental_debit",
                "counterparty": "FLEET_RENTAL_SOLUTIONS",
                "running_balance_zar": round(balance, 2)
            })

        # 5. Mid-month liquidity pinch (Around 12th-18th of month)
        if 12 <= day_of_month <= 18 and random.random() > 0.6:
            groceries_debit = round(random.uniform(180.0, 320.0), 2)
            balance = max(10.0, balance - groceries_debit)
            records.append({
                "twin_id": twin_id,
                "timestamp": day_date.replace(hour=19, minute=15),
                "amount_zar": -groceries_debit,
                "category": "household_groceries",
                "counterparty": "SHOPRITE_USAVE",
                "running_balance_zar": round(balance, 2)
            })

    return pd.DataFrame(records)
