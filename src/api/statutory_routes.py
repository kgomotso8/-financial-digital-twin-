from fastapi import APIRouter, Depends
from src.api.auth import verify_jwt
from src.wealth.sars_statutory import SARSStatutoryCalculator

router = APIRouter(prefix="/api/v1/statutory", tags=["Statutory"])

@router.get("/two-pot")
def two_pot_simulation(
    vested_balance: float,
    monthly_contribution: float,
    months_elapsed: int = 6,
    withdrawal: float = 0.0,
    baseline_income: float = 180000.0,
    arrears: float = 0.0,
    token: dict = Depends(verify_jwt)
):
    return SARSStatutoryCalculator.simulate_two_pot_system(
        vested_balance_as_at_aug_2024=vested_balance,
        monthly_contribution=monthly_contribution,
        months_elapsed_since_sept_2024=months_elapsed,
        requested_savings_withdrawal=withdrawal,
        baseline_annual_taxable_income=baseline_income,
        known_sars_arrears_or_penalties=arrears,
    )

# Placeholder endpoints for other statutory calculations – to be filled out as needed
@router.get("/section-11f")
def section_11f():
    return {"detail": "Not implemented yet"}

@router.get("/tfsa")
def tfsa():
    return {"detail": "Not implemented yet"}

@router.get("/nca")
def nca():
    return {"detail": "Not implemented yet"}
