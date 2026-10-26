import logging
from typing import List, Dict, Any, Optional
from dataclasses import dataclass
from src.core.config import settings

logger = logging.getLogger("KGRINXT_SCAM_DETECTOR")

@dataclass
class ScamAnalysisResult:
    is_suspicious: bool
    risk_level: str  # "Low", "Medium", "High"
    reason: str
    educational_tip: str

class ScamDetector:
    """
    Lightweight Scam Detection Engine for Financial Inclusion.
    Identifies predatory patterns common in the informal sector (e.g., 'Advance Fee' fraud,
    unusual rapid inflow/outflow cycles).
    """

    # Common predatory keywords in transaction descriptions
    PREDATORY_KEYWORDS = [
        "processing fee", "activation fee", "clearance fee", "lottery",
        "grant application fee", "urgent recovery", "prize money", "mashonisa"
    ]

    @classmethod
    def analyze_transaction(cls, transaction_desc: str, amount: float, direction: str = "inflow") -> ScamAnalysisResult:
        """
        Analyzes a single transaction for red flags.
        """
        desc_lower = transaction_desc.lower()

        # 1. Keyword Match
        for kw in cls.PREDATORY_KEYWORDS:
            if kw in desc_lower:
                return ScamAnalysisResult(
                    is_suspicious=True,
                    risk_level="High",
                    reason=f"Transaction contains suspicious keyword: '{kw}'. This looks like a common fee scam.",
                    educational_tip="Real grants or prizes never ask you to pay a 'processing fee' first. If they ask for money to give you money, it's a scam."
                )

        # 2. Amount Anomaly (Very small inflow followed by large outflow request - simulated)
        if direction == "inflow" and amount < 50.0:
            # In a real system, we'd check historical patterns.
            # Here we flag small 'test' deposits.
            return ScamAnalysisResult(
                is_suspicious=False,
                risk_level="Low",
                reason="Small deposit detected.",
                educational_tip="Be careful if someone sends you a small amount and then asks you to send a larger amount back for 'verification'."
            )

        return ScamAnalysisResult(
            is_suspicious=False,
            risk_level="Low",
            reason="No immediate red flags detected.",
            educational_tip="Always double-check the identity of anyone asking for your bank details."
        )

    @classmethod
    def analyze_history(cls, df_history) -> List[ScamAnalysisResult]:
        """
        Analyzes a transaction history for systemic patterns.
        """
        results = []
        # In a real implementation, we would iterate over transactions.
        # For the demo, we check the last few.
        if not df_history.empty:
            last_tx = df_history.iloc[-1]
            desc = last_tx.get("description", "Unknown")
            amt = last_tx.get("amount", 0.0)
            results.append(cls.analyze_transaction(desc, amt))

        return results
