"""statpilot.diagnostics — Assumption checking (normality, variance homogeneity)."""

from statpilot.diagnostics.normality import (
    NormalityResult,
    all_groups_normal,
    check_normality,
)
from statpilot.diagnostics.variance import VarianceResult, check_variance_homogeneity

__all__ = [
    "check_normality",
    "all_groups_normal",
    "NormalityResult",
    "check_variance_homogeneity",
    "VarianceResult",
]
