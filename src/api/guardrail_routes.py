from fastapi import APIRouter, Depends
from src.api.auth import verify_jwt
from src.core.models import MicroSweepProposal
from src.security.guardrails import DeterministicSafetyEngine

router = APIRouter(prefix="/api/v1/guardrail", tags=["Guardrail"])

@router.post("/evaluate-sweep")
def evaluate_sweep(proposal: MicroSweepProposal, token: dict = Depends(verify_jwt)):
    return DeterministicSafetyEngine.evaluate_sweep(proposal)
