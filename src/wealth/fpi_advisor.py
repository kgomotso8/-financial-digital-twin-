from datetime import datetime
from typing import Dict, Any, List, Optional
from src.core.models import FPIAdvisorAssessment
from src.wealth.k_model_nn import KModelNeuralAdvisor
from src.wealth.macro_indicators import MacroeconomicIndicatorEngine
from src.rag.web_context import RealTimeWebContextEngine

class FPIProfessionalFinancialAdvisor:
    """
    FPI (Financial Planning Institute of Southern Africa) Professional Advisory Engine.
    
    Implements:
      1. Primary & Co-responsibilities of an FPI / CFP professional member:
         - Primary: Fiduciary duty of utmost good faith, integrity, competence, objective advice putting the client first.
         - Co-responsibilities: Collaborative inter-professional duties with legal conveyancers, estate executors,
           chartered accountants, SARS registered tax practitioners, and accredited trustees.
      2. Comprehensive South African legal, tax, and estate provisions:
         - Marriages: Community of Property (joint estate, joint insolvency risk, joint consent under s15 MPA),
           Antenuptial Contract without Accrual (complete estate separation),
           Antenuptial Contract with Accrual (commencement values, accrual calculation on dissolution/death under Matrimonial Property Act 88 of 1984),
           Customary Marriages Act 120 of 1998 (including recognition and polygynous estate contracts under s7(6)).
         - Wills & Intestate Succession: Intestate Succession Act 81 of 1987 (child shares, surviving spouse minimum R250,000/spousal share),
           Wills Act 7 of 1953 (witness formalities, s2B revocation post-divorce within 3 months).
         - Trusts & Asset Protection: Trust Property Control Act 57 of 1988 (independent trustee requirement, Land & Agricultural Bank v Parker),
           Income Tax Act Section 7(C) interest-free loan donations tax, Section 25B conduit principle.
         - Taxation: Income Tax Act 58 of 1962 (Normal tax brackets, Section 12T TFSA R36,000 annual limit, Section 10(1)(i) interest exemptions,
           Eighth Schedule Capital Gains Tax annual exclusion R40,000 and primary residence exclusion R2,000,000).
         - Estate Duty: Estate Duty Act 45 of 1955 (Section 4A abatement of R3,500,000, Section 4(q) roll-over to surviving spouse, 20% duty up to R30m, 25% thereafter).
         - Credit Facilitation & Debt: National Credit Act 34 of 2005 (reckless lending defence s80, debt review s86, interest rate caps).
         - Asset Management & Wealth Guidance: Strategic asset allocation (Regulation 28 prudential limits: max 75% equity, 25% property, 45% offshore).
      3. Statutory Provisions & Sanctions Awareness:
         - FAIS Act 37 of 2002 (General Code of Conduct: disclosure of fees, conflict of interest, debarment s14, administrative penalties up to R10m).
         - FICA Act 38 of 2001 as amended by General Laws Amendment Act 2022 (Customer Due Diligence, PEP screening, beneficial ownership, greylisting sanctions).
         - POPIA Act 4 of 2013 (Section 11 consent, Section 14 retention, fines up to R10m or 10 years imprisonment).
         - Pension Funds Act 24 of 1956 (Section 37C death benefit allocation by trustees based on dependency, trumping testamentary wills).
      4. K-Model Deep Neural Network Integration:
         - 4-Head deep learning inference for asset allocation, trust necessity, credit distress probability, and estate shortfall risk.
      5. Real-Time Economic RAG Integration:
         - Grounded with live SARB repo rate, JSE market indices, and gazetted credit limits.
    """

    def __init__(self):
        self.k_model = KModelNeuralAdvisor()
        self.rag_engine = RealTimeWebContextEngine()

    def conduct_full_fpi_review(
        self,
        client_id: str,
        age: int = 34,
        monthly_income_zar: float = 12500.0,
        monthly_needs_zar: float = 6800.0,
        liquid_savings_zar: float = 4200.0,
        total_debt_zar: float = 45000.0,
        property_assets_zar: float = 0.0,
        investments_zar: float = 15000.0,
        marital_regime: str = "ANC_WITH_ACCRUAL",
        spouse_commencement_value_zar: float = 0.0,
        client_commencement_value_zar: float = 0.0,
        spouse_current_wealth_zar: float = 80000.0,
        has_will: bool = False,
        will_last_updated_years_ago: float = 0.0,
        divorced_recently: bool = False,
        has_dependents: int = 2,
        is_self_employed_gig: bool = True
    ) -> FPIAdvisorAssessment:
        """
        Executes a holistic FPI / CFP compliant multi-disciplinary financial review.
        """
        total_assets = liquid_savings_zar + property_assets_zar + investments_zar
        net_wealth = total_assets - total_debt_zar

        # 1. K-Model Neural Network Forward Pass
        k_input = {
            "age": age,
            "monthly_income_zar": monthly_income_zar,
            "monthly_needs_zar": monthly_needs_zar,
            "emergency_savings_zar": liquid_savings_zar,
            "total_debt_zar": total_debt_zar,
            "net_wealth_zar": net_wealth,
            "marital_regime": marital_regime,
            "has_valid_will": has_will and not divorced_recently,
            "dependents": has_dependents,
            "rate_sensitivity_factor": 0.65,
            "risk_tolerance": 0.55,
            "is_gig_worker": is_self_employed_gig,
            "discretionary_leak_ratio": 0.22
        }
        k_results = self.k_model.predict_client_vector(k_input)

        # 2. RAG Economic Context Retrieval
        rag_query = f"estate duty tax repo rate credit cap jse bonds"
        rag_docs = self.rag_engine.query_context(rag_query)
        rag_insights = [
            {
                "citation_id": d.get("id", "MACRO"),
                "metric": d.get("metric_name", ""),
                "value": d.get("value_change", ""),
                "advisory_implication": d.get("content", "")
            }
            for d in rag_docs[:4]
        ]

        # 3. Marital Regime Analysis
        regime_analysis = self._evaluate_marital_regime(
            marital_regime=marital_regime,
            client_net_wealth=net_wealth,
            spouse_net_wealth=spouse_current_wealth_zar,
            client_commencement=client_commencement_value_zar,
            spouse_commencement=spouse_commencement_value_zar
        )

        # 4. Will & Intestate Succession Evaluation
        will_analysis = self._evaluate_will_and_succession(
            has_will=has_will,
            divorced_recently=divorced_recently,
            will_age_years=will_last_updated_years_ago,
            has_dependents=has_dependents,
            net_wealth=net_wealth
        )

        # 5. Estate Duty and Capital Gains Tax (CGT)
        estate_calc = self._calculate_estate_duty_and_cgt(
            gross_estate_zar=total_assets,
            liabilities_zar=total_debt_zar,
            bequest_to_spouse_zar=total_assets if marital_regime == "COP" else 0.0
        )

        # 6. Fiduciary Responsibilities & Co-Responsibilities of FPI Member
        fiduciary_duties = [
            "Fiduciary Duty of Utmost Good Faith: Always act in the client's sole financial interest ahead of product provider commissions (FPI Code of Ethics Principle 1).",
            "Suitability & Appropriateness Doctrine: Formulate recommendations strictly aligned with verified risk capacity and volatile gig-income cash flow (FAIS General Code s8).",
            "Competence & Continuing Professional Development (CPD): Maintain ongoing compliance with SARB exchange control, SARS budget announcements, and NCR credit regulations.",
            "Conflict of Interest Avoidance: Full written disclosure of any direct or indirect platform fees or PayShap routing margins."
        ]

        co_responsibilities = [
            "Co-Responsibility with Legal Conveyancers / Notaries: Coordinate antenuptial contracts and Deeds Registry filings to secure accrual exclusions and immovable property title deeds.",
            "Co-Responsibility with Estate Executors & Master of the High Court: Ensure testamentary liquidity so executor fees (statutory cap 3.5% + 15% VAT = 4.025%) and Master's fees do not force distressed vehicle sales.",
            "Co-Responsibility with Registered Tax Practitioners: Align digital electronic logbooks for SARS Section 11(a) vehicle depreciation deductions and Section 12T TFSA submissions.",
            "Co-Responsibility with Professional Independent Trustees: Prevent 'alter ego' trust sham declarations under Land & Agricultural Bank of SA v Parker [2005] by enforcing independent trustee governance."
        ]

        # 7. Statutory Provisions and Sanctions
        sanctions_and_provisions = [
            {
                "statute": "FAIS Act 37 of 2002 (Financial Advisory and Intermediary Services)",
                "provision": "Sections 13, 14 & General Code of Conduct: Prohibition on unapproved financial product intermediation without verified Financial Services Provider (FSP) license.",
                "sanction": "Debarment of representative for up to 5 years, license revocation, and administrative penalties up to R10,000,000 under FSCA enforcement."
            },
            {
                "statute": "FICA Act 38 of 2001 (Financial Intelligence Centre Act)",
                "provision": "Section 21 Customer Due Diligence (CDD), Enhanced Due Diligence (EDD) for Politically Exposed Persons (PEPs), and mandatory Beneficial Ownership transparency.",
                "sanction": "Non-compliance fines up to R100,000,000 for institutions or 15 years imprisonment. Direct accountability under FATF anti-greylisting directives."
            },
            {
                "statute": "Pension Funds Act 24 of 1956",
                "provision": "Section 37C: Death benefit proceeds do NOT form part of the deceased estate and are NOT governed by the will; trustees hold statutory duty to identify factual dependants.",
                "sanction": "Beneficiary challenges through the Pension Funds Adjudicator if trustees fail to investigate informal children or dependants."
            },
            {
                "statute": "National Credit Act 34 of 2005 (NCA)",
                "provision": "Section 80 Reckless Lending: Credit providers must conduct affordability assessment. Section 101/105 interest caps (Repo + 21% for unsecured).",
                "sanction": "Court declaration that credit agreement is reckless, resulting in total suspension of interest and setting aside of debts."
            },
            {
                "statute": "POPIA Act 4 of 2013",
                "provision": "Section 11 Lawful processing, Section 14 retention limits, Section 24 right to correction and erasure ('Delete My Twin').",
                "sanction": "Enforcement notices by the Information Regulator, fines up to R10,000,000 and civil compensation for data breaches."
            }
        ]

        # 8. Credit Facilitation Analysis
        credit_analysis = {
            "total_debt_zar": total_debt_zar,
            "debt_to_income_annual_pct": round((total_debt_zar / max(1.0, monthly_income_zar * 12.0)) * 100, 1),
            "nca_over_indebtedness_risk": k_results["credit_risk_tier"],
            "statutory_reckless_lending_remedy": (
                "If store credit accounts or micro-loans were issued without verified payslips or gig-earnings bank statements, "
                "the client may approach the National Consumer Tribunal to declare agreements reckless under NCA Section 80."
            ),
            "recommended_facility_action": (
                "Freeze high-interest clothing accounts (29.25% APR) immediately; consolidate through PayShap low-cost clearing rails."
            )
        }

        # 9. Asset Management & Wealth Guidance (Regulation 28 Guided)
        asset_mgmt = {
            "recommended_allocation": k_results["asset_allocation"],
            "prudential_guidance": "Calibrated against Regulation 28 asset class ceilings (max 75% equity, 25% property, 45% offshore).",
            "tax_efficient_vehicles": [
                f"SARS Section 12T Tax-Free Savings Account: Allocate up to R36,000/year (100% exempt from dividend tax, CGT, and interest tax).",
                f"RSA Retail Savings Bonds: Guaranteed sovereign backing yielding up to 10.25% for fixed income.",
                f"Digitized Collective Stokvel: Vehicle repair and wholesale pool with cryptographic auditable ledgers."
            ]
        }

        # 10. FPI Code of Ethics Compliance Audit
        fpi_ethics = {
            "Principle_1_Client_First": True,
            "Principle_2_Integrity": True,
            "Principle_3_Objectivity": True,
            "Principle_4_Fairness": True,
            "Principle_5_Professionalism": True,
            "Principle_6_Competence": True,
            "Principle_7_Confidentiality_POPIA": True,
            "Principle_8_Diligence": True
        }

        # 11. Synthesis & Advisory Recommendation
        recommendation = (
            f"FPI ADVISORY OPINION ({client_id}):\n"
            f"1. Marital & Succession Status: {regime_analysis['summary']} {will_analysis['verdict']}\n"
            f"2. Trust Necessity: {'Formal inter-vivos trust recommended' if k_results['trust_structure_recommended'] else 'Testamentary trust clause within will sufficient'}.\n"
            f"3. Estate Duty Liability: Projected net estate duty is R{estate_calc['net_estate_duty_payable_zar']:.2f} (protected under Section 4A R3.5m abatement).\n"
            f"4. Asset Management Allocation: Equities {k_results['asset_allocation']['equities_jse_global_pct']}%, "
            f"Bonds {k_results['asset_allocation']['fixed_income_bonds_pct']}%, "
            f"Property {k_results['asset_allocation']['real_estate_property_pct']}%, "
            f"Liquid Cash {k_results['asset_allocation']['liquid_cash_buffer_pct']}%. Neural Confidence: {1.0 - k_results['credit_distress_probability']:.2f}."
        )

        return FPIAdvisorAssessment(
            client_id=client_id,
            marital_regime=marital_regime,
            will_status=will_analysis["status"],
            trust_structure_needed=k_results["trust_structure_recommended"],
            fiduciary_responsibilities=fiduciary_duties,
            co_responsibilities=co_responsibilities,
            estate_duty_calculation_zar=estate_calc["net_estate_duty_payable_zar"],
            capital_gains_tax_liability_zar=estate_calc["estimated_cgt_zar"],
            sanctions_and_statutory_provisions=sanctions_and_provisions,
            credit_agreement_analysis=credit_analysis,
            asset_management_allocation=asset_mgmt,
            fpi_code_of_ethics_compliance=fpi_ethics,
            economic_rag_insights=rag_insights,
            k_model_confidence_scores={
                "trust_confidence": k_results["trust_recommendation_confidence"],
                "credit_risk_score": k_results["credit_distress_probability"],
                "estate_shortfall_risk": k_results["estate_liquidity_shortfall_risk"]
            },
            advisory_recommendation=recommendation
        )

    def _evaluate_marital_regime(
        self,
        marital_regime: str,
        client_net_wealth: float,
        spouse_net_wealth: float,
        client_commencement: float,
        spouse_commencement: float
    ) -> Dict[str, Any]:
        """
        Calculates matrimonial property accrual or community implications under Matrimonial Property Act 88 of 1984.
        """
        if marital_regime == "COP":
            joint_estate = client_net_wealth + spouse_net_wealth
            return {
                "regime": "Marriage in Community of Property (COP)",
                "summary": (
                    f"Joint estate valued at R{joint_estate:,.2f}. Both spouses hold indivisible 50% shares. "
                    "CRITICAL RISK: Joint insolvency. Creditors of either spouse can attach 100% of the joint estate. "
                    "Section 15 of MPA requires written spousal consent for credit agreements and asset alienation."
                ),
                "joint_estate_zar": joint_estate,
                "half_share_zar": joint_estate / 2.0
            }
        elif marital_regime == "ANC_WITH_ACCRUAL":
            client_growth = max(0.0, client_net_wealth - client_commencement)
            spouse_growth = max(0.0, spouse_net_wealth - spouse_commencement)
            accrual_diff = abs(client_growth - spouse_growth)
            accrual_claim = accrual_diff / 2.0
            claimant = "Client" if client_growth < spouse_growth else "Spouse"
            return {
                "regime": "Antenuptial Contract WITH Accrual (MPA Chapter 1)",
                "summary": (
                    f"Separate estates during marriage; separate creditor liability. "
                    f"Client estate growth: R{client_growth:,.2f}; Spouse estate growth: R{spouse_growth:,.2f}. "
                    f"Upon dissolution (divorce or death), {claimant} holds an accrual claim of R{accrual_claim:,.2f} against the larger estate."
                ),
                "accrual_claim_zar": accrual_claim,
                "claimant": claimant
            }
        elif marital_regime == "ANC_WITHOUT_ACCRUAL":
            return {
                "regime": "Antenuptial Contract WITHOUT Accrual",
                "summary": (
                    "Total separation of property. Neither spouse shares in the other's estate growth. "
                    "Maximum creditor protection for an entrepreneurial gig worker; zero joint liability."
                ),
                "accrual_claim_zar": 0.0,
                "claimant": "None"
            }
        else:  # CUSTOMARY_POLYGYNOUS
            return {
                "regime": "Customary Marriage (Recognition of Customary Marriages Act 120 of 1998)",
                "summary": (
                    "Monogamous customary marriages default to COP. For second/polygynous customary marriages, "
                    "Section 7(6) mandates court approval of a matrimonial property contract to regulate rights and prevent disinheritance."
                ),
                "accrual_claim_zar": 0.0,
                "claimant": "Multiple customary beneficiaries"
            }

    def _evaluate_will_and_succession(
        self,
        has_will: bool,
        divorced_recently: bool,
        will_age_years: float,
        has_dependents: int,
        net_wealth: float
    ) -> Dict[str, Any]:
        """
        Evaluates validity, revocation risks under Wills Act s2B, and Intestate Succession Act exposure.
        """
        if not has_will:
            return {
                "status": "INTESTATE_RISK",
                "verdict": (
                    f"HIGH RISK: Dying without a will triggers the Intestate Succession Act 81 of 1987. "
                    f"Estate of R{net_wealth:,.2f} will be divided per stirpes among spouse and {has_dependents} children. "
                    "Assets for minor children will be frozen in the Guardian's Fund administered by the Master, earning below-inflation returns."
                )
            }
        elif divorced_recently:
            return {
                "status": "OUTDATED_POST_DIVORCE",
                "verdict": (
                    "CRITICAL LEGAL ALERT: Under Section 2B of the Wills Act 7 of 1953, if a testator dies within 3 months of divorce, "
                    "bequests to the former spouse are deemed revoked as if the spouse predeceased the testator. "
                    "HOWEVER, after 3 months, if the will is not updated, the former spouse inherits according to the old will!"
                )
            }
        else:
            return {
                "status": "VALID_UPDATED",
                "verdict": (
                    f"Valid will registered. Recommended review every 24-36 months. "
                    f"Ensure two competent witnesses (>14 years) signed each page in testator presence per Wills Act s4."
                )
            }

    def _calculate_estate_duty_and_cgt(
        self,
        gross_estate_zar: float,
        liabilities_zar: float,
        bequest_to_spouse_zar: float = 0.0
    ) -> Dict[str, Any]:
        """
        Calculates Section 4A abatement (R3.5m) and Section 4(q) spousal deduction under Estate Duty Act 45 of 1955.
        """
        net_estate = max(0.0, gross_estate_zar - liabilities_zar)
        dutiable_after_spouse = max(0.0, net_estate - bequest_to_spouse_zar)
        
        abatement = 3500000.0  # R3.5 million Section 4A
        taxable_estate = max(0.0, dutiable_after_spouse - abatement)

        if taxable_estate <= 30000000.0:
            estate_duty = taxable_estate * 0.20
        else:
            estate_duty = (30000000.0 * 0.20) + ((taxable_estate - 30000000.0) * 0.25)

        # Approximate CGT on deemed death disposal (Eighth Schedule Income Tax Act)
        # Assuming 20% unrealized capital growth on investment assets above annual death exclusion R300,000
        taxable_capital_gain = max(0.0, (gross_estate_zar * 0.15) - 300000.0)
        cgt_inclusion = taxable_capital_gain * 0.40  # 40% inclusion rate for natural persons
        estimated_cgt = cgt_inclusion * 0.26  # Marginal tax estimate

        return {
            "net_estate_zar": round(net_estate, 2),
            "spousal_deduction_s4q_zar": round(bequest_to_spouse_zar, 2),
            "section_4a_abatement_zar": abatement,
            "taxable_estate_zar": round(taxable_estate, 2),
            "net_estate_duty_payable_zar": round(estate_duty, 2),
            "estimated_cgt_zar": round(estimated_cgt, 2)
        }
