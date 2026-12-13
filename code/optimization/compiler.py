"""Compile measured candidates into a typed optimization problem.

This is the only place business rules become mathematics. Every exclusion
carries a reason, so a rejected option can always be explained to the client.
"""

from __future__ import annotations

import sys
from fractions import Fraction
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from math_engine.precision import usd_to_cents
from schemas import (
    BookingType,
    Eligibility,
    GroupCap,
    MeasurementStatus,
    Objective,
    Option,
)

# One cent is the selectable unit for a flexible advertising budget, so the
# solution lands on an exact cent.
CENT_UNIT = 1


class CompiledProblem:
    """Options, shared caps and the budget, plus the audit trail."""

    def __init__(
        self,
        options: List[Option],
        group_caps: List[GroupCap],
        budget_cents: int,
        rejections: Dict[str, str],
        notes: List[str],
    ):
        self.options = options
        self.group_caps = group_caps
        self.budget_cents = budget_cents
        self.rejections = rejections
        self.notes = notes

    @property
    def by_id(self) -> Dict[str, Option]:
        return {option.option_id: option for option in self.options}

    @property
    def selectable(self) -> List[Option]:
        return [option for option in self.options if option.is_selectable]


def option_id_for(ad_id: str, scope_id: str) -> str:
    return f"{ad_id}@{scope_id}"


def compile_problem(
    request,
    candidates: Sequence,
    directives,
    unit_value_usd_for: Optional[Dict[str, float]] = None,
) -> CompiledProblem:
    """Build the problem from candidates already measured at the cutoff.

    ``candidates`` are :class:`campaignpilot.metrics.Candidate` records: an ad
    variant in a placement, with its pooled spend, qualifying outcomes and
    secondary rate as of ``as_of``.
    """
    unit_value_usd_for = unit_value_usd_for or {}
    options: List[Option] = []
    rejections: Dict[str, str] = {}
    notes: List[str] = []
    budget_cents = usd_to_cents(request.budget_usd) or 0

    group_caps: Dict[str, GroupCap] = {}
    for candidate in candidates:
        scope = candidate.scope
        if not scope.is_eligible:
            continue
        if scope.scope_id in group_caps:
            continue
        cap_usd = scope.max_spend_usd
        cap_cents = budget_cents if cap_usd is None else (usd_to_cents(cap_usd) or 0)
        group_caps[scope.scope_id] = GroupCap(
            group_id=scope.scope_id,
            cap_cents=cap_cents,
            label=f"{scope.place_label()} placement cap",
        )

    reservation_mode = bool(getattr(directives, "projection_mode", False))

    for candidate in candidates:
        option_id = option_id_for(candidate.ad.ad_id, candidate.scope.scope_id)
        scope = candidate.scope
        spend_cents = usd_to_cents(candidate.spend_usd) or 0

        # --- hard eligibility gates, each with its own reason ---------------
        if not scope.is_eligible:
            rejections[option_id] = (
                f"{scope.scope_id} ({scope.place_label()}, {scope.audience}) is not an "
                f"eligible placement for this case."
            )
            continue
        if candidate.ad.is_peer:
            rejections[option_id] = (
                f"{candidate.ad.ad_id} is a peer advertisement; client funds cannot be "
                f"allocated to it."
            )
            continue
        if candidate.blocked_reason:
            rejections[option_id] = candidate.blocked_reason
            continue

        cap_cents = usd_to_cents(candidate.cap_usd) or 0
        if cap_cents <= 0:
            rejections[option_id] = (
                f"No spendable room remains for {candidate.ad.ad_id} in {scope.scope_id}."
            )
            continue

        secondary = candidate.secondary
        if secondary is None or secondary.meets_limit is not True:
            if secondary is not None and secondary.status == MeasurementStatus.PENDING.value:
                settles = f" It settles on {secondary.settles_on}." if secondary.settles_on else ""
                rejections[option_id] = (
                    f"{candidate.ad.ad_id} has no settled {request.secondary_metric} at the "
                    f"cutoff.{settles}"
                )
            elif secondary is not None and secondary.value is not None:
                rejections[option_id] = (
                    f"{candidate.ad.ad_id} records {secondary.value:g}% "
                    f"{request.secondary_metric} against a limit of "
                    f"{request.secondary_operator} {request.secondary_limit_pct:g}%."
                )
            else:
                rejections[option_id] = (
                    f"{candidate.ad.ad_id} has no usable {request.secondary_metric} at the cutoff."
                )
            continue

        outcomes = candidate.qualifying_outcomes
        bar = getattr(directives, "min_confirmed_outcomes", None)
        if bar is not None and (outcomes is None or outcomes < bar):
            rejections[option_id] = (
                f"{candidate.ad.ad_id} has {0 if outcomes is None else outcomes} confirmed "
                f"outcomes in {scope.scope_id}, under the {bar} the request requires before "
                f"funding an unproven option."
            )
            continue

        # --- the forward rate this option offers ---------------------------
        if reservation_mode:
            price_cents = usd_to_cents(candidate.reservation_price_usd) or cap_cents
            projected = candidate.projected_outcomes
            contribution_usd = candidate.contribution_per_outcome_usd
            if projected is None or contribution_usd is None or price_cents <= 0:
                rejections[option_id] = (
                    f"No signed contribution terms in force at the cutoff for "
                    f"{candidate.ad.ad_id} in {scope.scope_id}."
                )
                continue
            options.append(
                Option(
                    option_id=option_id,
                    ad_id=candidate.ad.ad_id,
                    scope_id=scope.scope_id,
                    booking_type=BookingType.FULL_BUDGET_RESERVATION,
                    unit_cost_cents=price_cents,
                    max_units=1,
                    expected_outcomes_per_unit=Fraction(projected),
                    contribution_per_outcome_cents=usd_to_cents(contribution_usd) or 0,
                    incentive_per_outcome_cents=usd_to_cents(request.incentive_cost_usd or 0) or 0,
                    group_ids=(scope.scope_id,),
                    fulfillment_capacity=_fulfillment_capacity(candidate),
                    eligibility=Eligibility.PASS,
                    evidence_refs=tuple(candidate.outcome_report_ids)
                    + tuple(candidate.secondary_report_ids),
                    exclusive_group="reservation",
                    observed_spend_cents=spend_cents,
                    observed_outcomes=outcomes,
                    primary_exact=candidate.primary.value if candidate.primary else None,
                    primary_status=MeasurementStatus.PROJECTED,
                )
            )
            continue

        if not spend_cents or outcomes is None or outcomes <= 0:
            rejections[option_id] = (
                f"{candidate.ad.ad_id} has no settled spend-and-outcome pair in "
                f"{scope.scope_id} to extrapolate from."
            )
            continue

        # Linear yield per cent of new spend, from matched history.
        outcomes_per_cent = Fraction(outcomes, spend_cents)
        unit_value_usd = unit_value_usd_for.get(
            candidate.ad.ad_id, request.outcome_value_usd
        )
        options.append(
            Option(
                option_id=option_id,
                ad_id=candidate.ad.ad_id,
                scope_id=scope.scope_id,
                booking_type=BookingType.FLEXIBLE,
                unit_cost_cents=CENT_UNIT,
                max_units=cap_cents,  # one unit is one cent
                expected_outcomes_per_unit=outcomes_per_cent,
                contribution_per_outcome_cents=usd_to_cents(unit_value_usd) or 0,
                incentive_per_outcome_cents=usd_to_cents(request.incentive_cost_usd or 0) or 0,
                group_ids=(scope.scope_id,),
                fulfillment_capacity=_fulfillment_capacity(candidate),
                eligibility=Eligibility.PASS,
                evidence_refs=tuple(candidate.outcome_report_ids)
                + tuple(candidate.secondary_report_ids),
                observed_spend_cents=spend_cents,
                observed_outcomes=outcomes,
                primary_exact=candidate.primary.value if candidate.primary else None,
                primary_status=MeasurementStatus(candidate.primary.status)
                if candidate.primary
                else MeasurementStatus.UNAVAILABLE,
            )
        )

    if reservation_mode:
        notes.append(
            "The reservations are full-budget alternatives, so at most one is taken and "
            "the money stays unallocated unless a projection is positive."
        )
    if getattr(directives, "min_confirmed_outcomes", None) is not None:
        notes.append(
            f"The request sets an evidence bar of {directives.min_confirmed_outcomes} "
            f"confirmed outcomes."
        )

    return CompiledProblem(
        options=options,
        group_caps=list(group_caps.values()),
        budget_cents=budget_cents,
        rejections=rejections,
        notes=notes,
    )


def _fulfillment_capacity(candidate) -> Optional[int]:
    """Remaining fulfillable units, where the ad limit records one."""
    limit = candidate.ad_limit
    if limit is None or limit.remaining_capacity is None:
        return None
    return int(limit.remaining_capacity)
