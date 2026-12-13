"""CampaignPilot deterministic math engine.

Standalone and independently testable: this package imports nothing from the
evidence layer, the optimizer, the agents or any model client, and needs no
network. Money is integer cents and comparisons are exact Fractions.
"""

from .precision import (
    cents_to_usd,
    exact_percent,
    exact_ratio,
    pp_cushion,
    satisfies,
    to_fraction,
    usd_to_cents,
)
from .metrics import (
    click_through_rate,
    combined_cost_per_outcome,
    cost_per_outcome,
    funnel_conversion_rate,
    outcomes_per_hundred_dollars,
    pooled_rate,
    secondary_rate,
    yield_per_dollar,
)
from .economics import break_even_contribution_cents, net_value_cents, net_value_per_dollar
from .bounds import BoundedRate, Headroom, bounded_rate, headroom
from .forecasting import Forecast, linear_yield, quoted_booking, whole_outcome_block

__all__ = [
    "usd_to_cents",
    "cents_to_usd",
    "exact_ratio",
    "exact_percent",
    "satisfies",
    "to_fraction",
    "pp_cushion",
    "cost_per_outcome",
    "click_through_rate",
    "funnel_conversion_rate",
    "yield_per_dollar",
    "outcomes_per_hundred_dollars",
    "secondary_rate",
    "pooled_rate",
    "combined_cost_per_outcome",
    "net_value_cents",
    "net_value_per_dollar",
    "break_even_contribution_cents",
    "BoundedRate",
    "Headroom",
    "bounded_rate",
    "headroom",
    "Forecast",
    "linear_yield",
    "whole_outcome_block",
    "quoted_booking",
]
