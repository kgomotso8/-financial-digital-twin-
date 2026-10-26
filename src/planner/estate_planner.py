# src/planner/estate_planner.py
"""Estate planning utilities.

This module offers a thin‑wrapper that combines the *FinancialBridgeModel*
(TFT + LSTM) with simple estate‑planning logic.  Everything is kept as a
placeholder – real‑world implementations would call legal‑document generators
and more sophisticated financial calculators.
"""

from typing import Dict, Any, List
from datetime import datetime

# Bridge model that provides forecasting / behavioural analysis
from src.model.bridge import FinancialBridgeModel


class EstatePlanner:
    """High‑level estate‑planning helper.

    * ``calculate_liquidation`` – aggregates balances, debts and investments
      into a net‑estate figure.
    * ``draft_will`` – returns a plain‑text will template populated with the
      client's name and the net‑estate amount.
    * ``client_questions`` – a static list of probing questions the twin can
      ask the client before finalising the estate plan.
    """

    def __init__(self, bridge: FinancialBridgeModel | None = None):
        # The bridge is optional – the planner works without it, but when
        # provided it can also surface a short‑term forecast.
        self.bridge = bridge or FinancialBridgeModel()

    # ---------------------------------------------------------------------
    # Core calculations
    # ---------------------------------------------------------------------
    def calculate_liquidation(self, data: Dict[str, float]) -> Dict[str, float]:
        """Return a simple liquidation summary.

        ``data`` is expected to contain at least:
        * ``liquid_balance`` – cash on hand
        * ``emergency_pocket`` – emergency reserves
        * ``investments`` – market‑linked assets
        * ``debt`` – total liabilities
        """
        liquid = data.get("liquid_balance", 0.0)
        emergency = data.get("emergency_pocket", 0.0)
        investments = data.get("investments", 0.0)
        debt = data.get("debt", 0.0)
        total_assets = liquid + emergency + investments
        net_estate = total_assets - debt
        return {
            "total_assets": total_assets,
            "total_liabilities": debt,
            "net_estate": net_estate,
        }

    def draft_will(self, client_name: str, net_estate: float) -> str:
        """Return a very simple will document.

        In a production system you would plug in a legal‑document generator
        (e.g., DocX templates, PDF rendering).  Here we just return a plain
        string with the most important fields.
        """
        return (
            f"Last Will and Testament of {client_name}\n"
            f"Generated on {datetime.now().strftime('%Y-%m-%d')}\n\n"
            f"I, {client_name}, being of sound mind, hereby bequeath my net "
            f"estate valued at ZAR {net_estate:,.2f} as follows:\n\n"
            "1.  To my spouse, the remainder of the estate after any specific "
            "legacies are satisfied.\n"
            "2.  To any dependents, equal shares of the remainder after debts "
            "and taxes are settled.\n\n"
            "Signed,\n"
            f"{client_name}\n"
        )

    def client_questions(self) -> List[Dict[str, str]]:
        """Return a list of questions the twin can ask the client.
        The UI can iterate over this list and display a ``st.text_input`` for
        each.
        """
        return [
            {"key": "spouse_name", "question": "Name of spouse (if any)"},
            {"key": "dependents", "question": "Number of dependents"},
            {"key": "special_gifts", "question": "Any specific gifts (e.g., family heirloom)"},
            {"key": "executor", "question": "Preferred executor of the will"},
            {"key": "guardian", "question": "Preferred guardian for minor dependents (if any)"},
            {"key": "special_bequests", "question": "Special bequests (charitable donations, etc.)"},
        ]

# End of estate_planner.py
