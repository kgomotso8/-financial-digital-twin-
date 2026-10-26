from decimal import Decimal
import pytest
from src.core.models import MicroSweepProposal
from src.security.guardrails import DeterministicSafetyEngine

def test_guardrail_clamps_above_10_percent():
    # Balance R1,000.00. 10% is R100.00. User/RL proposes R250.00.
    proposal = MicroSweepProposal(
        user_id="TEST_USER_1",
        current_liquid_balance=Decimal('1000.00'),
        proposed_micro_sweep=Decimal('250.00'),
        days_to_next_fixed_debit=10,
        fixed_debit_amount_due=Decimal('0.00')
    )
    result = DeterministicSafetyEngine.evaluate_sweep(proposal)
    assert result.is_approved is True
    assert result.sanitized_amount_zar == Decimal('100.00')
    assert result.projected_post_balance_zar == Decimal('900.00')

def test_guardrail_protects_minimum_250_buffer():
    # Balance R300.00. 10% is R30.00, post balance would be R270.00 (allowed).
    # But if balance is R260.00, 10% is R26.00, post balance would be R234.00 (< R250).
    proposal = MicroSweepProposal(
        user_id="TEST_USER_2",
        current_liquid_balance=Decimal('260.00'),
        proposed_micro_sweep=Decimal('26.00'),
        days_to_next_fixed_debit=10,
        fixed_debit_amount_due=Decimal('0.00')
    )
    result = DeterministicSafetyEngine.evaluate_sweep(proposal)
    assert result.sanitized_amount_zar == Decimal('10.00')
    assert result.projected_post_balance_zar == Decimal('250.00')

def test_guardrail_blocks_sweep_if_imminent_bill():
    # Bill of R400.00 due in 1 day. Balance is R500.00.
    # Residual after bill is R100.00 which is < R250.00. Sweep must be aborted (R0.00).
    proposal = MicroSweepProposal(
        user_id="TEST_USER_3",
        current_liquid_balance=Decimal('500.00'),
        proposed_micro_sweep=Decimal('20.00'),
        days_to_next_fixed_debit=1,
        fixed_debit_amount_due=Decimal('400.00')
    )
    result = DeterministicSafetyEngine.evaluate_sweep(proposal)
    assert result.is_approved is False
    assert result.sanitized_amount_zar == Decimal('0.00')

def test_guardrail_flags_2fa_for_large_transfer():
    # High balance R10,000.00. 10% is R1,000.00. Transfer >= R500 must require 2FA.
    proposal = MicroSweepProposal(
        user_id="TEST_USER_4",
        current_liquid_balance=Decimal('10000.00'),
        proposed_micro_sweep=Decimal('600.00'),
        days_to_next_fixed_debit=10,
        fixed_debit_amount_due=Decimal('0.00')
    )
    result = DeterministicSafetyEngine.evaluate_sweep(proposal)
    assert result.is_approved is True
    assert result.sanitized_amount_zar == Decimal('600.00')
    assert result.requires_step_up_2fa is True
