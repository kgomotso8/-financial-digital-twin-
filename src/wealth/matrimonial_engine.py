# src/wealth/matrimonial_engine.py
"""
South African Matrimonial Property & Insolvency Contagion Engine.

Implements Roman-Dutch matrimonial law and statutory frameworks:
1. Matrimonial Property Act 88 of 1984 (Accrual system calculation with CPI adjustment)
2. In Community of Property (ICOP) joint estate consolidation & joint consent rules
3. Insolvency Act 24 of 1936 Section 21 spousal contagion and asset release audit
"""

from dataclasses import dataclass
from typing import Dict, Any, List, Optional


@dataclass
class AccrualCalculationResult:
    spouse_a_name: str
    spouse_b_name: str
    spouse_a_net_final_zar: float
    spouse_b_net_final_zar: float
    spouse_a_cpi_adjusted_commencement_zar: float
    spouse_b_cpi_adjusted_commencement_zar: float
    spouse_a_accrual_zar: float
    spouse_b_accrual_zar: float
    accrual_difference_zar: float
    claimant_spouse: str
    payable_claim_zar: float
    summary: str


@dataclass
class Section21InsolvencyRiskResult:
    insolvent_spouse_name: str
    solvent_spouse_name: str
    marital_regime: str
    is_icop_joint_insolvency: bool
    solvent_spouse_assets_frozen_under_s21_zar: float
    proven_independent_assets_zar: float
    at_risk_unproven_assets_zar: float
    contagion_severity: str
    legal_defense_guidance: str


class SouthAfricanMatrimonialEngine:
    """
    Simulates Roman-Dutch matrimonial regime legal relationships,
    accrual claims, and Section 21 insolvency spillover risks.
    """

    @classmethod
    def calculate_matrimonial_accrual(
        cls,
        spouse_a_name: str,
        spouse_b_name: str,
        spouse_a_final_assets: float,
        spouse_a_final_liabilities: float,
        spouse_b_final_assets: float,
        spouse_b_final_liabilities: float,
        spouse_a_commencement_value: float = 0.0,
        spouse_b_commencement_value: float = 0.0,
        cpi_at_commencement: float = 100.0,
        cpi_at_dissolution: float = 145.0,
        spouse_a_excluded_assets: float = 0.0,
        spouse_b_excluded_assets: float = 0.0,
    ) -> AccrualCalculationResult:
        """
        Calculates statutory accrual under Section 4(1) of the Matrimonial Property Act 88 of 1984.
        Adjusts commencement values by the official headline CPI index.
        """
        cpi_ratio = cpi_at_dissolution / max(1.0, cpi_at_commencement)

        adj_commence_a = spouse_a_commencement_value * cpi_ratio
        adj_commence_b = spouse_b_commencement_value * cpi_ratio

        net_final_a = max(0.0, spouse_a_final_assets - spouse_a_final_liabilities)
        net_final_b = max(0.0, spouse_b_final_assets - spouse_b_final_liabilities)

        # Accrual cannot be negative (Section 4(1)(a))
        accrual_a = max(0.0, net_final_a - adj_commence_a - spouse_a_excluded_assets)
        accrual_b = max(0.0, net_final_b - adj_commence_b - spouse_b_excluded_assets)

        diff = abs(accrual_a - accrual_b)
        payable_claim = round(diff / 2.0, 2)

        if accrual_a < accrual_b:
            claimant = spouse_a_name
            summary = (
                f"{spouse_a_name}'s estate grew by R{accrual_a:,.2f} versus {spouse_b_name}'s R{accrual_b:,.2f}. "
                f"{spouse_a_name} has an enforceable accrual claim of R{payable_claim:,.2f} against {spouse_b_name}."
            )
        elif accrual_b < accrual_a:
            claimant = spouse_b_name
            summary = (
                f"{spouse_b_name}'s estate grew by R{accrual_b:,.2f} versus {spouse_a_name}'s R{accrual_a:,.2f}. "
                f"{spouse_b_name} has an enforceable accrual claim of R{payable_claim:,.2f} against {spouse_a_name}."
            )
        else:
            claimant = "None (Equal Accrual)"
            summary = "Both estates achieved identical accrual growth. No balancing claim arises."

        return AccrualCalculationResult(
            spouse_a_name=spouse_a_name,
            spouse_b_name=spouse_b_name,
            spouse_a_net_final_zar=round(net_final_a, 2),
            spouse_b_net_final_zar=round(net_final_b, 2),
            spouse_a_cpi_adjusted_commencement_zar=round(adj_commence_a, 2),
            spouse_b_cpi_adjusted_commencement_zar=round(adj_commence_b, 2),
            spouse_a_accrual_zar=round(accrual_a, 2),
            spouse_b_accrual_zar=round(accrual_b, 2),
            accrual_difference_zar=round(diff, 2),
            claimant_spouse=claimant,
            payable_claim_zar=payable_claim,
            summary=summary,
        )

    @classmethod
    def evaluate_section_21_insolvency_contagion(
        cls,
        insolvent_spouse_name: str,
        solvent_spouse_name: str,
        marital_regime: str,
        solvent_spouse_total_assets: float,
        solvent_spouse_proven_independent_assets: float = 0.0,
    ) -> Section21InsolvencyRiskResult:
        """
        Evaluates Section 21 of the Insolvency Act 24 of 1936.
        In ICOP, joint insolvency is absolute. In ANC, the solvent spouse's property
        still vests automatically in the Master/Trustee until proven independent.
        """
        is_icop = "COMMUNITY" in marital_regime.upper() and "OUT" not in marital_regime.upper()

        if is_icop:
            return Section21InsolvencyRiskResult(
                insolvent_spouse_name=insolvent_spouse_name,
                solvent_spouse_name=solvent_spouse_name,
                marital_regime="In Community of Property",
                is_icop_joint_insolvency=True,
                solvent_spouse_assets_frozen_under_s21_zar=round(solvent_spouse_total_assets, 2),
                proven_independent_assets_zar=0.0,
                at_risk_unproven_assets_zar=round(solvent_spouse_total_assets, 2),
                contagion_severity="CRITICAL_TOTAL_SEQUESTRATION",
                legal_defense_guidance=(
                    "Under Roman-Dutch joint estate rules, insolvency of one spouse automatically "
                    f"sequestrates both spouses. {solvent_spouse_name} is declared insolvent. "
                    "All joint and individual assets are attached."
                ),
            )

        # In Out of Community of Property marriages, Section 21 applies:
        frozen_assets = solvent_spouse_total_assets
        proven = min(solvent_spouse_proven_independent_assets, solvent_spouse_total_assets)
        at_risk = max(0.0, frozen_assets - proven)

        severity = "HIGH" if at_risk > 0 else "MODERATE"

        guidance = (
            f"Under Section 21 of the Insolvency Act 24 of 1936, the Master / Trustee automatically "
            f"attaches ALL R{frozen_assets:,.2f} of {solvent_spouse_name}'s assets despite an Antenuptial Contract. "
        )
        if proven > 0:
            guidance += (
                f"R{proven:,.2f} has documented chain-of-title under s21(2) and can be released. "
            )
        if at_risk > 0:
            guidance += (
                f"CRITICAL WARNING: R{at_risk:,.2f} lacks verifiable provenance and is vulnerable "
                "to liquidation for the creditors of the insolvent spouse."
            )

        return Section21InsolvencyRiskResult(
            insolvent_spouse_name=insolvent_spouse_name,
            solvent_spouse_name=solvent_spouse_name,
            marital_regime="Antenuptial Contract (Out of Community)",
            is_icop_joint_insolvency=False,
            solvent_spouse_assets_frozen_under_s21_zar=round(frozen_assets, 2),
            proven_independent_assets_zar=round(proven, 2),
            at_risk_unproven_assets_zar=round(at_risk, 2),
            contagion_severity=severity,
            legal_defense_guidance=guidance,
        )
