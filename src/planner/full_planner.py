# src/planner/full_planner.py
"""Full financial planning utilities.

This module aggregates advisory checks and warnings that a comprehensive
financial planner would provide.  The implementation is lightweight – each
method returns a list of dictionaries with ``title`` and ``content`` that
the Streamlit UI can render.  Real‑world projects can replace the placeholder
logic with calls to external APIs (SARS tax calculators, pension‑fund
services, investment‑vehicle risk models, etc.).
"""

from typing import List, Dict

class FullFinancialPlanner:
    """Container for advisory sections.

    Each static method returns a list of ``{'title': str, 'content': str}``
    entries.  The UI iterates over the list and displays them with
    ``st.warning``, ``st.info`` or ``st.success`` as appropriate.
    """

    @staticmethod
    def pension_funds_warning() -> List[Dict[str, str]]:
        return [{
            "title": "Pension Fund Compliance",
            "content": (
                "Ensure your pension fund contributions meet the minimum 8% of "
                "gross salary as per the Pension Funds Act. Late contributions may "
                "incur penalties and reduced tax benefits."
            ),
        }]

    @staticmethod
    def tax_e_filing_warning() -> List[Dict[str, str]]:
        return [{
            "title": "Tax e‑Filing Deadlines",
            "content": (
                "SARS e‑filing for individuals closes on 31 October each year. "
                "Over‑payments can be claimed as a tax credit; under‑payments "
                "incur interest at the prevailing SARS rate."
            ),
        }]

    @staticmethod
    def investment_vehicles() -> List[Dict[str, str]]:
        return [
            {"title": "Unit Trusts", "content": "Diversified exposure with low entry fees."},
            {"title": "Retirement Annuities", "content": "Tax‑deductible contributions, long‑term growth."},
            {"title": "Tax‑Free Savings Accounts (TFSA)", "content": "Annual limit R36 000, tax‑free growth."},
        ]

    @staticmethod
    def trusts_info() -> List[Dict[str, str]]:
        return [{
            "title": "Types of Trusts",
            "content": (
                "Family Trusts, Discretionary Trusts, and Special Trusts (e.g., "
                "charitable) each have distinct tax treatment under the Income "
                "Tax Act. Consult a qualified attorney for structuring."
            ),
        }]

    @staticmethod
    def loans_and_advantages() -> List[Dict[str, str]]:
        return [{
            "title": "Loan Structuring",
            "content": (
                "Secured loans (mortgages, vehicle finance) generally have lower "
                "interest rates than unsecured personal loans. Consider consolidating "
                "high‑interest debt to improve cash‑flow."
            ),
        }]

    @staticmethod
    def cpi_guidelines() -> List[Dict[str, str]]:
        return [{
            "title": "CPI Institute Guidelines",
            "content": (
                "Adjust budgeting assumptions each quarter based on the latest "
                "CPI (Consumer Price Index) published by Stats SA."
            ),
        }]

    @staticmethod
    def sars_risk_tolerance() -> List[Dict[str, str]]:
        return [{
            "title": "Risk Tolerance & SARB",
            "content": (
                "Align investment risk profile with SARB monetary policy – higher "
                "repo rates suggest moving towards lower‑volatility assets."
            ),
        }]

    @staticmethod
    def insurances_overview() -> List[Dict[str, str]]:
        return [
            {"title": "Life Insurance", "content": "Provides death benefit, can be used for estate planning."},
            {"title": "Disability Cover", "content": "Protects income in case of inability to work."},
            {"title": "Vehicle Insurance", "content": "Required by law; consider comprehensive cover for new cars."},
        ]

    @staticmethod
    def sanctions_7c_warning() -> List[Dict[str, str]]:
        return [{
            "title": "Section 7C Sanctions",
            "content": (
                "Non‑compliance with the Financial Intelligence Centre Act (FICA) may "
                "trigger Section 7C penalties. Maintain up‑to‑date KYC records."
            ),
        }]

    @staticmethod
    def tax_credits() -> List[Dict[str, str]]:
        return [{
            "title": "Available Tax Credits",
            "content": (
                "Medical expenses, retirement annuity contributions, and "
                "education expenses may qualify for tax credits."
            ),
        }]

    @staticmethod
    def budgeting_analysis() -> List[Dict[str, str]]:
        return [{
            "title": "Budgeting Tips",
            "content": (
                "Apply the 50/30/20 rule: 50 % needs, 30 % wants, 20 % savings/debt."
            ),
        }]

    @staticmethod
    def financial_statements() -> List[Dict[str, str]]:
        return [{
            "title": "Statement of Financial Position",
            "content": (
                "Assets = Liabilities + Equity. Review quarterly to track net "
                "worth growth."
            ),
        }]

    @staticmethod
    def transfer_duties() -> List[Dict[str, str]]:
        return [{
            "title": "Transfer Duty",
            "content": (
                "Calculated on property purchase price; rates are progressive. "
                "A R1 million property attracts ~8 % duty."
            ),
        }]

    @staticmethod
    def bond_calculation() -> List[Dict[str, str]]:
        return [{
            "title": "Bond Affordability",
            "content": (
                "Monthly repayment should not exceed 30 % of net disposable income. "
                "Use the amortisation formula to estimate payments."
            ),
        }]

    @staticmethod
    def car_buying_credit() -> List[Dict[str, str]]:
        return [{
            "title": "Car Buying & Credit Regulations",
            "content": (
                "Vehicle finance contracts must disclose APR, total cost of credit, "
                "and the right to rescind within 5 days."
            ),
        }]

    @staticmethod
    def credit_score_analysis() -> List[Dict[str, str]]:
        return [{
            "title": "Credit Score Factors",
            "content": (
                "Payment history (35 %), credit utilisation (30 %), length of credit "
                "history (15 %), new credit (10 %), and credit mix (10 %)."
            ),
        }]

    @staticmethod
    def retirement_drawdown() -> List[Dict[str, str]]:
        """Guidance on sustainable retirement drawdown rates."""
        return [{
            "title": "Retirement Drawdown",
            "content": (
                "A common rule is the 4% safe withdrawal rate: withdraw no more "
                "than 4% of your retirement portfolio in the first year, then "
                "adjust for inflation. Adjust downwards if market volatility is "
                "high or if you expect a longer lifespan."
            ),
        }]

    @staticmethod
    def healthcare_budgeting() -> List[Dict[str, str]]:
        """Advice on budgeting for healthcare expenses in retirement."""
        return [{
            "title": "Healthcare Budgeting",
            "content": (
                "Factor in medical aid premiums, out‑of‑pocket costs, and "
                "potential long‑term care. A rule of thumb is to allocate 5‑10% "
                "of post‑retirement income to healthcare."
            ),
        }]

    @staticmethod
    def inflation_hedging() -> List[Dict[str, str]]:
        """Advice on assets that protect against inflation."""
        return [
            {
                "title": "Inflation‑Linked Bonds",
                "content": "South African Inflation‑Linked Savings Bonds (ILSB) adjust principal with CPI, preserving purchasing power."
            },
            {
                "title": "Real Estate",
                "content": "Property values and rental income tend to rise with inflation, offering a hedge over the long term."
            },
            {
                "title": "Commodities",
                "content": "Investing in commodities (gold, energy) can provide a store of value during rising price environments."
            },
        ]

    @staticmethod
    def estate_tax_planning() -> List[Dict[str, str]]:
        """Guidance on minimizing estate taxes and duties."""
        return [
            {
                "title": "Utilise Exemptions",
                "content": "Each year, a certain amount can be transferred tax‑free between spouses and to dependants."
            },
            {
                "title": "Trust Structures",
                "content": "Placing assets in a family trust can spread tax exposure and provide control over distribution."
            },
            {
                "title": "Lifetime Donations",
                "content": "Strategic gifting before death reduces the taxable estate and may lower transfer duty."
            },
        ]
