"""
Variance homogeneity diagnostics.

Uses Levene's test (with the default median-based centre) which is
robust to non-normality.  Bartlett's test is more powerful when data
are normal but is sensitive to departures from normality — Levene's is
the safer default for an automated pipeline where normality has already
been checked but we do not know the underlying distribution.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from scipy import stats


@dataclass(frozen=True)
class VarianceResult:
    """
    Result of Levene's test for variance homogeneity.

    Attributes
    ----------
    statistic : float
        Levene's W statistic.
    p_value : float
        p-value for the test.
    is_homogeneous : bool
        True if p_value >= alpha (fail to reject equal variances).
    alpha : float
        Significance level used.
    group_variances : dict[str, float]
        Sample variance per group for informational display.
    """

    statistic: float
    p_value: float
    is_homogeneous: bool
    alpha: float
    group_variances: dict[str, float]


def check_variance_homogeneity(
    group_data: dict[str, list[float]],
    alpha: float = 0.05,
) -> VarianceResult:
    """
    Run Levene's test for equality of variances across groups.

    Parameters
    ----------
    group_data : dict[str, list[float]]
        Mapping of group label → list of observations.
    alpha : float, default 0.05
        Significance level.

    Returns
    -------
    VarianceResult
        Named result object with statistic, p-value, and interpretation.

    Examples
    --------
    >>> import numpy as np
    >>> rng = np.random.default_rng(0)
    >>> data = {"A": rng.normal(0, 1, 30).tolist(), "B": rng.normal(0, 1, 30).tolist()}
    >>> res = check_variance_homogeneity(data)
    >>> res.is_homogeneous
    True
    """
    arrays = [np.asarray(v, dtype=float) for v in group_data.values()]
    labels = list(group_data.keys())

    stat, p_value = stats.levene(*arrays, center="median")

    group_variances = {
        label: float(np.var(arr, ddof=1)) for label, arr in zip(labels, arrays, strict=False)
    }

    return VarianceResult(
        statistic=float(stat),
        p_value=float(p_value),
        is_homogeneous=bool(p_value >= alpha),
        alpha=alpha,
        group_variances=group_variances,
    )
