"""Experiment mathematics (section 3.7).

A completed comparison is a measurement. A proposed test is a cost and a
calendar, never an allocation: its money is quoted separately from the rollout
and is never deducted from the client's committed budget.
"""

from __future__ import annotations

import sys
from dataclasses import dataclass, field
from datetime import date, timedelta
from fractions import Fraction
from pathlib import Path
from typing import List, Optional

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from math_engine.precision import exact_percent, to_fraction
from schemas import MeasurementStatus


@dataclass(frozen=True)
class CompletedComparison:
    """Two settled arms, differenced."""

    comparison_id: str
    arm_a_id: str
    arm_b_id: str
    cpa_a_cents: Optional[Fraction]
    cpa_b_cents: Optional[Fraction]
    rate_a_pct: Optional[Fraction]
    rate_b_pct: Optional[Fraction]
    delta_cpa_cents: Optional[Fraction]
    delta_rate_pp: Optional[Fraction]
    winner_arm_id: Optional[str]
    evidence_refs: tuple = ()

    @property
    def delta_cpa_usd(self) -> Optional[float]:
        return None if self.delta_cpa_cents is None else round(float(self.delta_cpa_cents) / 100, 2)

    @property
    def delta_rate(self) -> Optional[float]:
        return None if self.delta_rate_pp is None else round(float(self.delta_rate_pp), 2)


def compare_completed(
    comparison_id: str,
    arm_a_id: str,
    arm_b_id: str,
    spend_a_cents: Optional[int],
    outcomes_a: Optional[int],
    spend_b_cents: Optional[int],
    outcomes_b: Optional[int],
    returns_a: Optional[int] = None,
    reviewed_a: Optional[int] = None,
    returns_b: Optional[int] = None,
    reviewed_b: Optional[int] = None,
    evidence_refs: tuple = (),
) -> CompletedComparison:
    """dCPA = CPA_B - CPA_A and dR = R_B - R_A, each only where both arms settled."""

    def cpa(spend, outcomes):
        if spend is None or not outcomes:
            return None
        return Fraction(spend, outcomes)

    cpa_a = cpa(spend_a_cents, outcomes_a)
    cpa_b = cpa(spend_b_cents, outcomes_b)
    rate_a = exact_percent(returns_a, reviewed_a)
    rate_b = exact_percent(returns_b, reviewed_b)

    delta_cpa = None if cpa_a is None or cpa_b is None else cpa_b - cpa_a
    delta_rate = None if rate_a is None or rate_b is None else rate_b - rate_a

    winner = None
    if cpa_a is not None and cpa_b is not None and cpa_a != cpa_b:
        winner = arm_a_id if cpa_a < cpa_b else arm_b_id

    return CompletedComparison(
        comparison_id=comparison_id,
        arm_a_id=arm_a_id,
        arm_b_id=arm_b_id,
        cpa_a_cents=cpa_a,
        cpa_b_cents=cpa_b,
        rate_a_pct=rate_a,
        rate_b_pct=rate_b,
        delta_cpa_cents=delta_cpa,
        delta_rate_pp=delta_rate,
        winner_arm_id=winner,
        evidence_refs=evidence_refs,
    )


@dataclass
class ProposedTest:
    """A costed, dated test design. Quoted, never committed."""

    arm_media_cents: int
    arm_count: int
    setup_fee_cents: int
    total_cost_cents: int
    remaining_budget_cents: Optional[int]
    shortfall_cents: Optional[int]
    budget_feasible: Optional[bool]
    start_on: Optional[date] = None
    delivery_days: Optional[int] = None
    reporting_days: Optional[int] = None
    result_on: Optional[date] = None
    deadline: Optional[date] = None
    deadline_feasible: Optional[bool] = None
    notes: List[str] = field(default_factory=list)

    @property
    def total_cost_usd(self) -> float:
        return round(self.total_cost_cents / 100, 2)

    @property
    def shortfall_usd(self) -> Optional[float]:
        return None if self.shortfall_cents is None else round(self.shortfall_cents / 100, 2)

    @property
    def feasible(self) -> Optional[bool]:
        """Feasible only where every stated condition is satisfied."""
        checks = [c for c in (self.budget_feasible, self.deadline_feasible) if c is not None]
        if not checks:
            return None
        return all(checks)

    def to_json(self) -> dict:
        return {
            "total_cost_usd": self.total_cost_usd,
            "arm_media_usd": round(self.arm_media_cents / 100, 2),
            "arms": self.arm_count,
            "setup_fee_usd": round(self.setup_fee_cents / 100, 2),
            "remaining_budget_usd": (
                None
                if self.remaining_budget_cents is None
                else round(self.remaining_budget_cents / 100, 2)
            ),
            "shortfall_usd": self.shortfall_usd,
            "budget_feasible": self.budget_feasible,
            "result_on": None if self.result_on is None else self.result_on.isoformat(),
            "deadline": None if self.deadline is None else self.deadline.isoformat(),
            "deadline_feasible": self.deadline_feasible,
            "feasible": self.feasible,
            "status": "proposed_test",
            "notes": list(self.notes),
        }


def design_proposed_test(
    arm_media_cents: int,
    arm_count: int = 2,
    setup_fee_cents: int = 0,
    remaining_budget_cents: Optional[int] = None,
    start_on: Optional[date] = None,
    delivery_days: Optional[int] = None,
    reporting_days: Optional[int] = None,
    deadline: Optional[date] = None,
) -> ProposedTest:
    """C_test = C_A + C_B + C_setup, with budget and deadline feasibility.

    The cost is checked against the budget the request says is *remaining*, not
    against the committed rollout: a proposed test is never funded out of money
    already allocated.
    """
    total = arm_media_cents * arm_count + setup_fee_cents

    shortfall = None
    budget_feasible = None
    if remaining_budget_cents is not None:
        shortfall = max(0, total - remaining_budget_cents)
        budget_feasible = shortfall == 0

    result_on = None
    deadline_feasible = None
    notes: List[str] = []
    if start_on is not None and delivery_days is not None and reporting_days is not None:
        result_on = start_on + timedelta(days=delivery_days + reporting_days)
        if deadline is not None:
            deadline_feasible = result_on <= deadline
            if not deadline_feasible:
                notes.append(
                    f"The result lands on {result_on.isoformat()}, after the "
                    f"{deadline.isoformat()} deadline."
                )
    elif deadline is not None:
        notes.append("The request gives a deadline but no delivery and reporting durations.")

    if budget_feasible is False:
        notes.append(
            f"The test costs ${total / 100:.2f} against "
            f"${remaining_budget_cents / 100:.2f} remaining, a shortfall of "
            f"${shortfall / 100:.2f}."
        )

    return ProposedTest(
        arm_media_cents=arm_media_cents,
        arm_count=arm_count,
        setup_fee_cents=setup_fee_cents,
        total_cost_cents=total,
        remaining_budget_cents=remaining_budget_cents,
        shortfall_cents=shortfall,
        budget_feasible=budget_feasible,
        start_on=start_on,
        delivery_days=delivery_days,
        reporting_days=reporting_days,
        result_on=result_on,
        deadline=deadline,
        deadline_feasible=deadline_feasible,
        notes=notes,
    )
