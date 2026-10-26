import logging




from decimal import Decimal, ROUND_HALF_UP
from src.brain.naive_engine import naive_engine
from typing import Tuple
from src.core.models import MicroSweepProposal, GuardrailValidationResult
from src.core.config import settings

logger = logging.getLogger("KGRINXT_GUARDRAILS")

class DeterministicSafetyEngine:
    """
    Zero-Trust Deterministic Financial Guardrails Layer.
    Guarantees mathematical safety invariants for all autonomous RL micro-actions.
    No LLM, RL agent, or external API can override these deterministic constraints.
    """
    MINIMUM_LIQUID_BUFFER_ZAR = Decimal(str(settings.MINIMUM_LIQUID_BUFFER_ZAR))
    MAX_SWEEP_FRACTION = Decimal(str(settings.MAX_SWEEP_PERCENT_LIMIT))
    TWO_FACTOR_TRIGGER_ZAR = Decimal(str(settings.TWO_FACTOR_TRIGGER_ZAR))

    @classmethod
    def evaluate_sweep(cls, proposal: MicroSweepProposal) -> GuardrailValidationResult:
        """
        Evaluates a proposed micro-sweep against hardcoded South African banking safety rules.
        """
        current_balance = proposal.current_liquid_balance
        requested_sweep = proposal.proposed_micro_sweep
        days_to_bill = proposal.days_to_next_fixed_debit
        bill_amount = proposal.fixed_debit_amount_due

        # Rule 1: Imminent bill check (Due in <= 48 hours)
        if days_to_bill <= 2 and bill_amount > Decimal('0.00'):
            residual_after_bill = current_balance - bill_amount
            if residual_after_bill < cls.MINIMUM_LIQUID_BUFFER_ZAR:
                logger.warning(
                    f"GUARDRAIL ABORT: Imminent debit of R{bill_amount} in {days_to_bill} days. "
                    f"Residual R{residual_after_bill} violates R{cls.MINIMUM_LIQUID_BUFFER_ZAR} buffer."
                )
                return GuardrailValidationResult(
                    is_approved=False,
                    requested_amount_zar=requested_sweep,
                    sanitized_amount_zar=Decimal('0.00'),
                    rejection_or_clamp_reason=f"We've paused this saving because you have a bill of R{bill_amount:.2f} due in {days_to_bill} days, and we want to make sure you have enough to pay it first.",
                    requires_step_up_2fa=False,
                    projected_post_balance_zar=current_balance
                )

        # Rule 2: Upper Ceiling Clamp (Never exceed 10% of current liquid balance)
        max_allowed_by_percentage = (current_balance * cls.MAX_SWEEP_FRACTION).quantize(
            Decimal('0.01'), rounding=ROUND_HALF_UP
        )
        
        sanitized_amount = min(requested_sweep, max_allowed_by_percentage)
        clamp_reasons = []
        # Rule 4: Naïve balance limit – do not allow a sweep exceeding 50 % of the naïve snapshot balance
        naive_snapshot = naive_engine.get(proposal.user_id)
        naive_balance = naive_snapshot.get('liquid_balance_zar')
        if naive_balance is not None:
            naive_balance_dec = Decimal(str(naive_balance))
            naive_limit = (naive_balance_dec * Decimal('0.5')).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
            if requested_sweep > naive_limit:
                clamp_reasons.append(
                    f"Requested R{requested_sweep:.2f} exceeds 50% of naive balance R{naive_balance_dec:.2f}. Clamped to R{naive_limit:.2f}."
                )
                sanitized_amount = min(sanitized_amount, naive_limit)

        if requested_sweep > max_allowed_by_percentage:
            clamp_reasons.append(
                f"Requested R{requested_sweep:.2f} exceeded 10% balance ceiling. Clamped to R{max_allowed_by_percentage:.2f}."
            )

        # Rule 3: Absolute Post-Sweep Balance Floor (Never breach R250.00)
        projected_balance = current_balance - sanitized_amount
        if projected_balance < cls.MINIMUM_LIQUID_BUFFER_ZAR:
            safe_allowable_sweep = max(Decimal('0.00'), current_balance - cls.MINIMUM_LIQUID_BUFFER_ZAR)
            if safe_allowable_sweep < sanitized_amount:
                clamp_reasons.append(
                    f"Protecting mandatory R{cls.MINIMUM_LIQUID_BUFFER_ZAR:.2f} emergency liquidity floor. "
                    f"Sweep reduced from R{sanitized_amount:.2f} to R{safe_allowable_sweep:.2f}."
                )
                sanitized_amount = safe_allowable_sweep

        final_projected_balance = current_balance - sanitized_amount
        requires_2fa = sanitized_amount >= cls.TWO_FACTOR_TRIGGER_ZAR

        reason_text = " | ".join(clamp_reasons) if clamp_reasons else "Approved by deterministic safety checks."

        return GuardrailValidationResult(
            is_approved=sanitized_amount > Decimal('0.00'),
            requested_amount_zar=requested_sweep,
            sanitized_amount_zar=sanitized_amount,
            rejection_or_clamp_reason=reason_text,
            requires_step_up_2fa=requires_2fa,
            projected_post_balance_zar=final_projected_balance
        )
