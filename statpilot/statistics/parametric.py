"""
Parametric statistical tests.

Thin wrappers over scipy.stats that:
1. Return a standardised ``TestOutput`` namedtuple so callers never have to
   pattern-match on which test was run.
2. Enforce consistent keyword arguments and two-sided tests by default.
3. Add APA-style significance markers to results.
"""

from __future__ import annotations

from typing import NamedTuple

from scipy import stats


class TestOutput(NamedTuple):
    """
    Standardised result container shared by all test functions.

    Attributes
    ----------
    statistic : float
        Test statistic value (t, F, etc.).
    p_value : float
        Two-sided p-value.
    significance : str
        APA significance marker: ``"***"`` (p<.001), ``"**"`` (p<.01),
        ``"*"`` (p<.05), or ``"ns"`` (not significant).
    df : float or None
        Degrees of freedom, if applicable.
    """

    statistic: float
    p_value: float
    significance: str
    df: float | None = None


def _sig_marker(p: float) -> str:
    """Return APA significance marker for a p-value."""
    if p < 0.001:
        return "***"
    if p < 0.01:
        return "**"
    if p < 0.05:
        return "*"
    return "ns"


def independent_ttest(a: list[float], b: list[float]) -> TestOutput:
    """
    Independent samples t-test (Student's t-test, equal variances assumed).

    Parameters
    ----------
    a : list[float]
        Observations for group 1.
    b : list[float]
        Observations for group 2.

    Returns
    -------
    TestOutput
        Standardised result with statistic, p-value, significance, and df.

    Examples
    --------
    >>> import numpy as np
    >>> rng = np.random.default_rng(0)
    >>> a = rng.normal(0, 1, 30).tolist()
    >>> b = rng.normal(1, 1, 30).tolist()
    >>> result = independent_ttest(a, b)
    >>> result.p_value < 0.05
    True
    """
    result = stats.ttest_ind(a, b, equal_var=True)
    df = float(result.df) if hasattr(result, "df") else float(len(a) + len(b) - 2)
    return TestOutput(
        statistic=float(result.statistic),
        p_value=float(result.pvalue),
        significance=_sig_marker(float(result.pvalue)),
        df=df,
    )


def welch_ttest(a: list[float], b: list[float]) -> TestOutput:
    """
    Welch's t-test (unequal variances, two independent groups).

    Parameters
    ----------
    a : list[float]
        Observations for group 1.
    b : list[float]
        Observations for group 2.

    Returns
    -------
    TestOutput
    """
    result = stats.ttest_ind(a, b, equal_var=False)
    df = float(result.df) if hasattr(result, "df") else None
    return TestOutput(
        statistic=float(result.statistic),
        p_value=float(result.pvalue),
        significance=_sig_marker(float(result.pvalue)),
        df=df,
    )


def paired_ttest(a: list[float], b: list[float]) -> TestOutput:
    """
    Paired samples t-test.

    Parameters
    ----------
    a : list[float]
        Pre-treatment (or condition 1) observations.
    b : list[float]
        Post-treatment (or condition 2) observations.

    Returns
    -------
    TestOutput

    Raises
    ------
    ValueError
        If ``a`` and ``b`` have different lengths.
    """
    if len(a) != len(b):
        raise ValueError(f"Paired t-test requires equal-length groups, got {len(a)} and {len(b)}.")
    result = stats.ttest_rel(a, b)
    df = float(len(a) - 1)
    return TestOutput(
        statistic=float(result.statistic),
        p_value=float(result.pvalue),
        significance=_sig_marker(float(result.pvalue)),
        df=df,
    )


def one_way_anova(*groups: list[float]) -> TestOutput:
    """
    One-way ANOVA for three or more independent groups.

    Parameters
    ----------
    *groups : list[float]
        Variable number of group observation lists.  Pass at least 2.

    Returns
    -------
    TestOutput
        Statistic is the F-statistic.  ``df`` holds the *between-groups*
        degrees of freedom (df1 = k-1).

    Examples
    --------
    >>> import numpy as np
    >>> rng = np.random.default_rng(0)
    >>> g1 = rng.normal(0, 1, 20).tolist()
    >>> g2 = rng.normal(1, 1, 20).tolist()
    >>> g3 = rng.normal(2, 1, 20).tolist()
    >>> result = one_way_anova(g1, g2, g3)
    >>> result.p_value < 0.05
    True
    """
    result = stats.f_oneway(*groups)
    k = len(groups)
    df_between = float(k - 1)
    return TestOutput(
        statistic=float(result.statistic),
        p_value=float(result.pvalue),
        significance=_sig_marker(float(result.pvalue)),
        df=df_between,
    )
