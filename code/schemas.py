"""Shared typed contracts and enums.

Imported by every layer. Holds no logic beyond value validation so that it
creates no dependency cycle.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from fractions import Fraction
from typing import Dict, List, Optional, Sequence


class MeasurementStatus(str, Enum):
    """Status vocabulary published in the output contract."""

    CONFIRMED = "confirmed"
    PENDING = "pending"
    UNAVAILABLE = "unavailable"
    PARTIAL_WINDOW = "partial_window"
    PROJECTED = "projected"


class Eligibility(str, Enum):
    """Three-state eligibility. UNKNOWN never silently becomes PASS."""

    PASS = "PASS"
    FAIL = "FAIL"
    UNKNOWN = "UNKNOWN"


class Objective(str, Enum):
    COST_PER_OUTCOME = "cost_per_outcome"
    NET_VALUE = "net_value"
    MAX_CONFIRMED_OUTCOMES = "max_confirmed_outcomes"


class Policy(str, Enum):
    """Optimization policies, mapped from the request's objective and prose."""

    EFFICIENCY = "EFFICIENCY"
    FILL = "FILL"
    VOLUME = "VOLUME"
    NET_VALUE = "NET_VALUE"


class BookingType(str, Enum):
    FLEXIBLE = "flexible"          # divisible to the cent
    FULL_BUDGET_RESERVATION = "full_budget_reservation"   # all-or-nothing


class SourceType(str, Enum):
    REQUEST = "request"
    BRIEF = "brief"
    SCOPE = "scope"
    AD = "ad"
    DELIVERY = "delivery"
    OUTCOME_REPORT = "outcome_report"
    SECONDARY_REPORT = "secondary_report"
    AD_LIMIT = "ad_limit"
    AB_TEST = "ab_test"
    VIDEO_SEGMENT = "video_segment"
    MEDIA = "media"


class Verdict(str, Enum):
    PASS = "PASS"
    FAIL = "FAIL"
    REVIEW = "REVIEW"


@dataclass(frozen=True)
class Quantity:
    """A measured value with its status and the records behind it.

    ``exact`` keeps the unrounded value so eligibility is never decided on a
    display figure. ``value`` is the 2-dp figure published in the output.
    """

    exact: Optional[Fraction]
    status: MeasurementStatus
    unit: str
    provenance: tuple = ()
    detail: str = ""

    @property
    def value(self) -> Optional[float]:
        if self.exact is None:
            return None
        return round(float(self.exact), 2)

    @property
    def is_settled(self) -> bool:
        return self.status in (
            MeasurementStatus.CONFIRMED,
            MeasurementStatus.PARTIAL_WINDOW,
        )

    def with_provenance(self, *source_ids: str) -> "Quantity":
        merged = tuple(dict.fromkeys(self.provenance + tuple(source_ids)))
        return Quantity(self.exact, self.status, self.unit, merged, self.detail)


@dataclass(frozen=True)
class EvidenceRecord:
    """One retrieved record, normalized and traceable."""

    source_id: str
    source_type: SourceType
    case_id: Optional[str] = None
    campaign_id: Optional[str] = None
    delivery_id: Optional[str] = None
    scope_id: Optional[str] = None
    ad_id: Optional[str] = None
    observed_at: Optional[str] = None
    published_at: Optional[str] = None
    effective_at: Optional[str] = None
    measurement_window: Optional[str] = None
    raw_values: Dict[str, object] = field(default_factory=dict)
    normalized_values: Dict[str, object] = field(default_factory=dict)
    status: MeasurementStatus = MeasurementStatus.CONFIRMED
    source_reference: str = ""

    @property
    def visible_at(self) -> Optional[str]:
        """The date this record becomes usable for a decision."""
        return self.published_at or self.effective_at or self.observed_at


@dataclass(frozen=True)
class ExcludedEvidence:
    """Material evidence deliberately kept out, with the reason."""

    source_id: str
    reason: str
    dated: Optional[str] = None
    cutoff: Optional[str] = None


@dataclass
class Option:
    """One fundable advertising option, as the optimizer sees it."""

    option_id: str
    ad_id: str
    scope_id: str
    booking_type: BookingType
    unit_cost_cents: int                 # cost of one selectable unit
    max_units: int                       # individual capacity in units
    expected_outcomes_per_unit: Fraction  # q_i
    contribution_per_outcome_cents: int = 0   # v_i
    incentive_per_outcome_cents: int = 0      # d_i
    group_ids: tuple = ()                # shared-capacity groups (placement caps)
    fulfillment_capacity: Optional[int] = None
    eligibility: Eligibility = Eligibility.PASS
    rejection_reason: Optional[str] = None
    evidence_refs: tuple = ()
    exclusive_group: Optional[str] = None
    # Reporting aids, not used by the solver
    observed_spend_cents: int = 0
    observed_outcomes: Optional[int] = None
    primary_exact: Optional[Fraction] = None
    primary_status: MeasurementStatus = MeasurementStatus.UNAVAILABLE

    @property
    def is_selectable(self) -> bool:
        return (
            self.eligibility is Eligibility.PASS
            and self.max_units > 0
            and self.unit_cost_cents > 0
        )

    @property
    def max_spend_cents(self) -> int:
        return self.unit_cost_cents * self.max_units

    def net_value_per_unit_cents(self) -> Fraction:
        """(q * (v - d) - p) for one selectable unit."""
        margin = self.contribution_per_outcome_cents - self.incentive_per_outcome_cents
        return self.expected_outcomes_per_unit * margin - self.unit_cost_cents


@dataclass
class GroupCap:
    """A capacity shared by several options, such as a placement cap."""

    group_id: str
    cap_cents: int
    label: str = ""


@dataclass
class AllocationResult:
    """What the optimizer decided, in cents."""

    policy: Policy
    units: Dict[str, int] = field(default_factory=dict)
    spend_cents: Dict[str, int] = field(default_factory=dict)
    unallocated_cents: int = 0
    expected_outcomes: Fraction = Fraction(0)
    net_value_cents: Fraction = Fraction(0)
    status: str = "optimal"
    solver_message: str = ""
    binding_constraints: List[str] = field(default_factory=list)

    @property
    def allocated_cents(self) -> int:
        return sum(self.spend_cents.values())

    @property
    def funded_option_ids(self) -> List[str]:
        return [oid for oid, cents in self.spend_cents.items() if cents > 0]


@dataclass
class CounterfactualResult:
    """One re-solved alternative. Hypothetical, and labelled as such."""

    question: str
    available: bool
    delta_outcomes: Optional[Fraction] = None
    delta_spend_cents: Optional[int] = None
    delta_net_value_cents: Optional[Fraction] = None
    detail: str = ""
    binding_before: List[str] = field(default_factory=list)
    binding_after: List[str] = field(default_factory=list)
    additional_budget_required_cents: Optional[int] = None
    evidence_required: Optional[str] = None

    def to_json(self) -> dict:
        return {
            "question": self.question,
            "available": self.available,
            "delta_outcomes": (
                None if self.delta_outcomes is None else round(float(self.delta_outcomes), 2)
            ),
            "delta_spend_usd": (
                None if self.delta_spend_cents is None else round(self.delta_spend_cents / 100, 2)
            ),
            "delta_net_value_usd": (
                None
                if self.delta_net_value_cents is None
                else round(float(self.delta_net_value_cents) / 100, 2)
            ),
            "additional_budget_required_usd": (
                None
                if self.additional_budget_required_cents is None
                else round(self.additional_budget_required_cents / 100, 2)
            ),
            "evidence_required": self.evidence_required,
            "binding_constraints_before": list(self.binding_before),
            "binding_constraints_after": list(self.binding_after),
            "status": "hypothetical",
            "detail": self.detail,
        }


class SolverError(RuntimeError):
    """Raised when the optimizer cannot produce a verified solution.

    Never caught and turned into an allocation: a failed solve is an execution
    error recorded against the case.
    """
