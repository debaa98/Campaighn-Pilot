"""Mixed-integer allocation over the compiled option set.

Variables are selectable units. A flexible advertising budget uses one cent as
the unit, so the solution lands on an exact cent. A full-budget reservation is
binary: it is taken whole or not at all.

Every solution returned by HiGHS is re-verified in exact integer arithmetic
before it leaves this module. A timeout, an infeasible model, a non-integral
booking or any violated constraint raises :class:`SolverError`; none of them is
converted into a financial recommendation.
"""

from __future__ import annotations

import sys
from fractions import Fraction
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from schemas import (
    AllocationResult,
    BookingType,
    Eligibility,
    GroupCap,
    Option,
    Policy,
    SolverError,
)

from .objective import tie_break_rate, unit_rate

try:
    from scipy.optimize import Bounds, LinearConstraint, milp
    from scipy.sparse import csr_matrix

    _HAVE_SCIPY = True
except ImportError:  # pragma: no cover - exercised only without scipy
    _HAVE_SCIPY = False


# Fractions are exact but HiGHS needs floats. Scaling the objective keeps small
# per-cent rates well away from the solver's feasibility tolerance.
_OBJECTIVE_SCALE = 10**6
_DEFAULT_TIME_LIMIT_S = 30.0


class Allocator:
    """Solve one allocation problem under one policy."""

    def __init__(
        self,
        options: Sequence[Option],
        budget_cents: int,
        group_caps: Sequence[GroupCap] = (),
        time_limit_s: float = _DEFAULT_TIME_LIMIT_S,
    ):
        if budget_cents < 0:
            raise ValueError("budget cannot be negative")
        self.all_options = list(options)
        self.options = [o for o in options if o.is_selectable]
        self.budget_cents = int(budget_cents)
        self.group_caps = list(group_caps)
        self.time_limit_s = time_limit_s

    # ------------------------------------------------------------------ solve

    def solve(self, policy: Policy) -> AllocationResult:
        if not self.options:
            return self._empty(policy, "no selectable option")
        if policy is Policy.EFFICIENCY:
            return self._solve_efficiency()
        return self._solve_linear(policy)

    def _empty(self, policy: Policy, message: str) -> AllocationResult:
        return AllocationResult(
            policy=policy,
            units={},
            spend_cents={},
            unallocated_cents=self.budget_cents,
            expected_outcomes=Fraction(0),
            net_value_cents=Fraction(0),
            status="optimal",
            solver_message=message,
        )

    # ---------------------------------------------------------------- the LP

    def _build(self, objective_rates: Sequence[Fraction]):
        """Objective, bounds, integrality and constraint matrix."""
        n = len(self.options)
        costs = np.array(
            [-float(rate) * _OBJECTIVE_SCALE for rate in objective_rates], dtype=float
        )
        upper = np.array([float(o.max_units) for o in self.options], dtype=float)
        bounds = Bounds(lb=np.zeros(n), ub=upper)
        integrality = np.ones(n)

        rows: List[np.ndarray] = []
        lower_limits: List[float] = []
        upper_limits: List[float] = []
        labels: List[str] = []

        # Global budget.
        rows.append(np.array([float(o.unit_cost_cents) for o in self.options]))
        lower_limits.append(0.0)
        upper_limits.append(float(self.budget_cents))
        labels.append("budget")

        # Shared capacity, which is how a placement cap binds every variant in it.
        for cap in self.group_caps:
            row = np.array(
                [
                    float(o.unit_cost_cents) if cap.group_id in o.group_ids else 0.0
                    for o in self.options
                ]
            )
            if not row.any():
                continue
            rows.append(row)
            lower_limits.append(0.0)
            upper_limits.append(float(cap.cap_cents))
            labels.append(f"group:{cap.group_id}")

        # Fulfillment capacity, expressed in outcomes rather than dollars.
        for index, option in enumerate(self.options):
            if option.fulfillment_capacity is None:
                continue
            row = np.zeros(len(self.options))
            row[index] = float(option.expected_outcomes_per_unit)
            rows.append(row)
            lower_limits.append(0.0)
            upper_limits.append(float(option.fulfillment_capacity))
            labels.append(f"fulfillment:{option.option_id}")

        # Mutually exclusive fixed reservations: at most one may be taken.
        exclusive_groups: Dict[str, List[int]] = {}
        for index, option in enumerate(self.options):
            if option.exclusive_group:
                exclusive_groups.setdefault(option.exclusive_group, []).append(index)
        for group_id, indices in exclusive_groups.items():
            row = np.zeros(len(self.options))
            for index in indices:
                row[index] = 1.0
            rows.append(row)
            lower_limits.append(0.0)
            upper_limits.append(1.0)
            labels.append(f"exclusive:{group_id}")

        constraints = LinearConstraint(
            csr_matrix(np.vstack(rows)), np.array(lower_limits), np.array(upper_limits)
        )
        return costs, bounds, integrality, constraints, labels

    def _run(
        self,
        objective_rates: Sequence[Fraction],
        policy: Policy,
        locks: Sequence[Tuple[Sequence[Fraction], Fraction]] = (),
    ) -> List[int]:
        if not _HAVE_SCIPY:
            raise SolverError(
                "scipy.optimize.milp is unavailable; install scipy to solve allocations"
            )
        costs, bounds, integrality, constraints, _ = self._build(objective_rates)
        models = [constraints]
        for rates, target in locks:
            # Hold an earlier stage at its optimum. The tolerance absorbs the
            # solver's own feasibility slack, never a whole selectable unit.
            row = csr_matrix(np.array([[float(rate) for rate in rates]]))
            models.append(
                LinearConstraint(row, np.array([float(target) - 1e-6]), np.array([np.inf]))
            )
        outcome = milp(
            c=costs,
            constraints=models,
            integrality=integrality,
            bounds=bounds,
            options={"time_limit": self.time_limit_s, "presolve": True},
        )
        if outcome.status == 1:
            raise SolverError(f"solver hit its time limit after {self.time_limit_s}s")
        if outcome.status == 2:
            raise SolverError("the allocation model is infeasible")
        if outcome.status == 3:
            raise SolverError("the allocation model is unbounded")
        if outcome.status != 0 or outcome.x is None:
            raise SolverError(f"solver returned status {outcome.status}: {outcome.message}")

        units: List[int] = []
        for index, raw in enumerate(outcome.x):
            if not np.isfinite(raw):
                raise SolverError(f"non-finite unit count for {self.options[index].option_id}")
            rounded = int(round(raw))
            if abs(raw - rounded) > 1e-4:
                raise SolverError(
                    f"non-integral booking for {self.options[index].option_id}: {raw!r}"
                )
            units.append(max(0, rounded))
        return units

    def _solve_linear(self, policy: Policy) -> AllocationResult:
        """Lexicographic solve: primary objective, tie-break, then canonical form.

        The third stage matters. Two ad variants in one placement can carry
        identical spend and identical confirmed outcomes, which makes several
        allocations exactly equally good. Without a deterministic rule HiGHS
        picks one arbitrarily and the same input can produce different output
        between runs, so the final stage minimises the option-id rank: the
        lowest ad id wins a true tie.
        """
        stages: List[Tuple[Sequence[Fraction], str]] = [
            ([unit_rate(option, policy) for option in self.options], "maximize"),
        ]
        secondary = [tie_break_rate(option, policy) for option in self.options]
        if any(rate != 0 for rate in secondary):
            stages.append((secondary, "maximize"))
        ranks = {
            option_id: index
            for index, option_id in enumerate(
                sorted(option.option_id for option in self.options)
            )
        }
        stages.append(
            ([Fraction(ranks[option.option_id]) for option in self.options], "minimize")
        )

        units: Optional[List[int]] = None
        locks: List[Tuple[Sequence[Fraction], Fraction]] = []
        for rates, direction in stages:
            signed = [rate if direction == "maximize" else -rate for rate in rates]
            try:
                candidate = self._run(signed, policy, locks)
            except SolverError:
                if units is None:
                    raise  # the primary objective is not optional
                break  # a later refinement may fail; the earlier optimum stands
            units = candidate
            achieved = sum(signed[i] * candidate[i] for i in range(len(candidate)))
            locks.append((signed, achieved))

        assert units is not None
        return self._finalize(policy, units)

    def _solve_efficiency(self) -> AllocationResult:
        """POLICY 1: minimise blended cost per outcome over positive allocations.

        Blended cost is a ratio of two linear forms, so it is minimised by
        solving one linear feasibility problem per candidate cost level. With a
        linear yield per option the optimum always sits at the best single
        achievable rate, so the search is over the distinct option rates, each
        then filled as far as the caps allow. Among equally efficient solutions
        the largest supported spend wins, as the specification requires.
        """
        best: Optional[List[int]] = None
        best_rate: Optional[Fraction] = None
        best_spend = -1

        rates = sorted(
            {option.expected_outcomes_per_unit for option in self.options}, reverse=True
        )
        for rate in rates:
            if rate <= 0:
                continue
            subset = [
                index
                for index, option in enumerate(self.options)
                if option.expected_outcomes_per_unit >= rate
            ]
            units = [0] * len(self.options)
            remaining = self.budget_cents
            group_room = {cap.group_id: cap.cap_cents for cap in self.group_caps}
            ordered = sorted(
                subset,
                key=lambda i: (
                    -self.options[i].expected_outcomes_per_unit,
                    self.options[i].option_id,
                ),
            )
            for index in ordered:
                option = self.options[index]
                room = min(option.max_spend_cents, remaining)
                for group_id in option.group_ids:
                    if group_id in group_room:
                        room = min(room, group_room[group_id])
                if room <= 0:
                    continue
                take_units = room // option.unit_cost_cents
                if take_units <= 0:
                    continue
                spend = take_units * option.unit_cost_cents
                units[index] = take_units
                remaining -= spend
                for group_id in option.group_ids:
                    if group_id in group_room:
                        group_room[group_id] -= spend
            spend_total = sum(
                units[i] * self.options[i].unit_cost_cents for i in range(len(units))
            )
            if spend_total <= 0:
                continue
            outcomes = sum(
                self.options[i].expected_outcomes_per_unit * units[i]
                for i in range(len(units))
            )
            blended = Fraction(spend_total) / outcomes if outcomes else None
            if blended is None:
                continue
            if best_rate is None or blended < best_rate or (
                blended == best_rate and spend_total > best_spend
            ):
                best_rate = blended
                best = units
                best_spend = spend_total

        if best is None:
            return self._empty(Policy.EFFICIENCY, "no option with positive yield")
        return self._finalize(Policy.EFFICIENCY, best)

    # ------------------------------------------------------------- finalize

    def _finalize(self, policy: Policy, units: Sequence[int]) -> AllocationResult:
        spend = {
            option.option_id: units[index] * option.unit_cost_cents
            for index, option in enumerate(self.options)
            if units[index] > 0
        }
        selected = {
            option.option_id: units[index]
            for index, option in enumerate(self.options)
            if units[index] > 0
        }
        outcomes = sum(
            option.expected_outcomes_per_unit * units[index]
            for index, option in enumerate(self.options)
        )
        net = sum(
            option.net_value_per_unit_cents() * units[index]
            for index, option in enumerate(self.options)
        )
        result = AllocationResult(
            policy=policy,
            units=selected,
            spend_cents=spend,
            unallocated_cents=self.budget_cents - sum(spend.values()),
            expected_outcomes=outcomes,
            net_value_cents=net,
            status="optimal",
        )
        self.verify(result)
        result.binding_constraints = self.binding(result)
        return result

    # --------------------------------------------------------------- verify

    def verify(self, result: AllocationResult) -> None:
        """Re-check every constraint in exact integer arithmetic."""
        by_id = {option.option_id: option for option in self.all_options}

        for option_id, cents in result.spend_cents.items():
            option = by_id.get(option_id)
            if option is None:
                raise SolverError(f"solution references unknown option {option_id}")
            if cents < 0:
                raise SolverError(f"negative allocation for {option_id}")
            if option.eligibility is not Eligibility.PASS:
                raise SolverError(f"{option_id} is not eligible but received money")
            if cents > option.max_spend_cents:
                raise SolverError(
                    f"{option_id} received {cents} cents over its cap of "
                    f"{option.max_spend_cents}"
                )
            if cents % option.unit_cost_cents != 0:
                raise SolverError(f"{option_id} allocation is not a whole number of units")
            if option.booking_type is BookingType.FULL_BUDGET_RESERVATION:
                if cents not in (0, option.max_spend_cents):
                    raise SolverError(
                        f"{option_id} is an all-or-nothing reservation but was part-funded"
                    )

        allocated = sum(result.spend_cents.values())
        if allocated > self.budget_cents:
            raise SolverError(
                f"allocated {allocated} cents over the budget of {self.budget_cents}"
            )
        if result.unallocated_cents != self.budget_cents - allocated:
            raise SolverError("unallocated budget does not reconcile")
        if result.unallocated_cents < 0:
            raise SolverError("unallocated budget is negative")

        for cap in self.group_caps:
            spent = sum(
                cents
                for option_id, cents in result.spend_cents.items()
                if cap.group_id in by_id[option_id].group_ids
            )
            if spent > cap.cap_cents:
                raise SolverError(
                    f"group {cap.group_id} spent {spent} cents over its cap of {cap.cap_cents}"
                )

        for option_id, selected_units in result.units.items():
            option = by_id[option_id]
            if option.fulfillment_capacity is None:
                continue
            projected = option.expected_outcomes_per_unit * selected_units
            if projected > option.fulfillment_capacity:
                raise SolverError(
                    f"{option_id} projects {float(projected):.2f} outcomes over its "
                    f"fulfillment capacity of {option.fulfillment_capacity}"
                )

        exclusive_taken: Dict[str, int] = {}
        for option_id in result.spend_cents:
            group = by_id[option_id].exclusive_group
            if group:
                exclusive_taken[group] = exclusive_taken.get(group, 0) + 1
        for group, count in exclusive_taken.items():
            if count > 1:
                raise SolverError(f"{count} options funded in exclusive group {group}")

    def binding(self, result: AllocationResult) -> List[str]:
        """Constraints sitting exactly at their bound in this solution."""
        by_id = {option.option_id: option for option in self.all_options}
        binding: List[str] = []
        if result.unallocated_cents == 0 and result.spend_cents:
            binding.append("budget")
        for option_id, cents in result.spend_cents.items():
            if cents == by_id[option_id].max_spend_cents:
                binding.append(f"cap:{option_id}")
        for cap in self.group_caps:
            spent = sum(
                cents
                for option_id, cents in result.spend_cents.items()
                if cap.group_id in by_id[option_id].group_ids
            )
            if spent == cap.cap_cents and cap.cap_cents > 0:
                binding.append(f"group:{cap.group_id}")
        return binding


def solve(
    options: Sequence[Option],
    budget_cents: int,
    policy: Policy,
    group_caps: Sequence[GroupCap] = (),
    time_limit_s: float = _DEFAULT_TIME_LIMIT_S,
) -> AllocationResult:
    return Allocator(options, budget_cents, group_caps, time_limit_s).solve(policy)
