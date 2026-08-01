"""
Normality diagnostics.

Implements per-group Shapiro-Wilk normality testing.  Shapiro-Wilk is
preferred over Kolmogorov-Smirnov for small samples (n < 50) which are
the most common case in research data.  For n >= 50, the test is still
valid but the interpretation note changes (large samples almost always
reject normality even for approximately-normal distributions).
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from scipy import stats


@dataclass(frozen=True)
class NormalityResult:
    """
    Result of a Shapiro-Wilk normality test for a single group.

    Attributes
    ----------
    group : str
        Group label.
    statistic : float
        Shapiro-Wilk W statistic.
    p_value : float
        p-value for the test.
    is_normal : bool
        True if p_value >= alpha (fail to reject normality).
    n : int
        Number of observations in the group.
    alpha : float
        Significance level used.
    warning : str or None
        Non-fatal warning message (e.g., large n caveat).
    """

    group: str
    statistic: float
    p_value: float
    is_normal: bool
    n: int
    alpha: float
    warning: str | None = None


def check_normality(
    group_data: dict[str, list[float]],
    alpha: float = 0.05,
) -> dict[str, NormalityResult]:
    """
    Run Shapiro-Wilk normality test for each group.

    Parameters
    ----------
    group_data : dict[str, list[float]]
        Mapping of group label → list of observations.
    alpha : float, default 0.05
        Significance level.  Groups with p_value >= alpha are treated as normal.

    Returns
    -------
    dict[str, NormalityResult]
        One NormalityResult per group key.

    Notes
    -----
    Shapiro-Wilk requires n >= 3.  If any group has fewer than 3 observations
    the result is still computed but ``is_normal`` will be False and a warning
    is attached.

    For n >= 50, the test has very high power and may reject normality for
    distributions that are practically normal.  A warning is attached to
    flag this to callers.

    Examples
    --------
    >>> import numpy as np
    >>> rng = np.random.default_rng(42)
    >>> data = {"A": rng.normal(0, 1, 30).tolist(), "B": rng.exponential(1, 30).tolist()}
    >>> results = check_normality(data)
    >>> results["A"].is_normal
    True
    """
    results: dict[str, NormalityResult] = {}

    for group, values in group_data.items():
        arr = np.asarray(values, dtype=float)
        n = len(arr)
        warning: str | None = None

        if n < 3:
            # scipy raises with n < 3; treat as non-normal
            results[group] = NormalityResult(
                group=group,
                statistic=float("nan"),
                p_value=0.0,
                is_normal=False,
                n=n,
                alpha=alpha,
                warning=f"Group '{group}' has only {n} observation(s); "
                "normality cannot be assessed (n < 3).",
            )
            continue

        if n >= 50:
            warning = (
                f"Group '{group}' has n={n}. With large samples, Shapiro-Wilk "
                "has very high power and may reject normality even for approximately "
                "normal distributions.  Visually inspect the distribution."
            )

        stat, p_value = stats.shapiro(arr)
        results[group] = NormalityResult(
            group=group,
            statistic=float(stat),
            p_value=float(p_value),
            is_normal=bool(p_value >= alpha),
            n=n,
            alpha=alpha,
            warning=warning,
        )

    return results


def all_groups_normal(normality_results: dict[str, NormalityResult]) -> bool:
    """
    Return True if every group passed the normality test.

    Parameters
    ----------
    normality_results : dict[str, NormalityResult]
        Output of ``check_normality()``.

    Returns
    -------
    bool
    """
    return all(r.is_normal for r in normality_results.values())
