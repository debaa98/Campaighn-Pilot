"""Constrained allocation: compile business rules, then solve them exactly."""

from .allocator import Allocator, solve
from .oracle import exhaustive_optimum
from .objective import policy_for_request, unit_rate

__all__ = ["Allocator", "solve", "exhaustive_optimum", "policy_for_request", "unit_rate"]
