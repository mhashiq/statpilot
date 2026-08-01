"""
Effect size calculations.

Cohen's d with pooled standard deviation for two-group comparisons.
Eta-squared (η²) for ANOVA results.
Rank-biserial r for Mann-Whitney U.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class EffectSizeResult:
    """
    Effect size result with value and verbal interpretation.

    Attributes
    ----------
    label : str
        Name of the effect size measure (e.g., ``"Cohen's d"``).
    value : float
        Numeric effect size value.
    interpretation : str
        Verbal label: ``"negligible"``, ``"small"``, ``"medium"``, or ``"large"``.
    """

    label: str
    value: float
    interpretation: str


def _cohens_d_interpretation(d: float) -> str:
    """Return Cohen's d verbal interpretation (Cohen, 1988)."""
    abs_d = abs(d)
    if abs_d < 0.2:
        return "negligible"
    if abs_d < 0.5:
        return "small"
    if abs_d < 0.8:
        return "medium"
    return "large"


def cohens_d(a: list[float], b: list[float]) -> EffectSizeResult:
    """
    Compute Cohen's d using pooled standard deviation.

    Parameters
    ----------
    a : list[float]
        Observations for group 1.
    b : list[float]
        Observations for group 2.

    Returns
    -------
    EffectSizeResult
        d value, label ``"Cohen's d"``, and verbal interpretation.

    Notes
    -----
    Uses the pooled standard deviation formula::

        s_pooled = sqrt(((n1-1)*s1^2 + (n2-1)*s2^2) / (n1+n2-2))
        d = (mean1 - mean2) / s_pooled

    Returns ``d = 0.0`` when both groups are identical.

    References
    ----------
    Cohen, J. (1988). *Statistical power analysis for the behavioral sciences*
    (2nd ed.). Erlbaum.

    Examples
    --------
    >>> result = cohens_d([1.0, 2.0, 3.0], [1.0, 2.0, 3.0])
    >>> result.value
    0.0
    >>> result.interpretation
    'negligible'
    """
    arr_a = np.asarray(a, dtype=float)
    arr_b = np.asarray(b, dtype=float)

    n1, n2 = len(arr_a), len(arr_b)
    if n1 + n2 <= 2:
        return EffectSizeResult(
            label="Cohen's d",
            value=0.0,
            interpretation="negligible",
        )
    mean_diff = float(np.mean(arr_a) - np.mean(arr_b))

    s1_sq = float(np.var(arr_a, ddof=1)) if n1 > 1 else 0.0
    s2_sq = float(np.var(arr_b, ddof=1)) if n2 > 1 else 0.0

    pooled_var = ((n1 - 1) * s1_sq + (n2 - 1) * s2_sq) / (n1 + n2 - 2)
    s_pooled = math.sqrt(pooled_var) if pooled_var > 0 else 0.0

    d = mean_diff / s_pooled if s_pooled > 0 else 0.0

    return EffectSizeResult(
        label="Cohen's d",
        value=round(d, 4),
        interpretation=_cohens_d_interpretation(d),
    )


def eta_squared_anova(ss_between: float, ss_total: float) -> EffectSizeResult:
    """
    Compute eta-squared (η²) for one-way ANOVA.

    Parameters
    ----------
    ss_between : float
        Sum of squares between groups.
    ss_total : float
        Total sum of squares.

    Returns
    -------
    EffectSizeResult
        η² value and interpretation.
    """
    eta2 = ss_between / ss_total if ss_total > 0 else 0.0

    if eta2 < 0.01:
        interp = "negligible"
    elif eta2 < 0.06:
        interp = "small"
    elif eta2 < 0.14:
        interp = "medium"
    else:
        interp = "large"

    return EffectSizeResult(
        label="Eta-squared (η²)",
        value=round(eta2, 4),
        interpretation=interp,
    )


def rank_biserial_r(a: list[float], b: list[float], u_statistic: float) -> EffectSizeResult:
    """
    Compute rank-biserial correlation r for Mann-Whitney U.

    Parameters
    ----------
    a : list[float]
        Group 1 observations.
    b : list[float]
        Group 2 observations.
    u_statistic : float
        U statistic from ``mann_whitney()``.

    Returns
    -------
    EffectSizeResult
        r value in [-1, 1] and interpretation.

    Notes
    -----
    r = 1 - (2 * U) / (n1 * n2)
    """
    n1, n2 = len(a), len(b)
    r = 1.0 - (2.0 * u_statistic) / (n1 * n2) if n1 * n2 > 0 else 0.0
    r = max(-1.0, min(1.0, r))

    abs_r = abs(r)
    if abs_r < 0.1:
        interp = "negligible"
    elif abs_r < 0.3:
        interp = "small"
    elif abs_r < 0.5:
        interp = "medium"
    else:
        interp = "large"

    return EffectSizeResult(
        label="Rank-biserial r",
        value=round(r, 4),
        interpretation=interp,
    )
