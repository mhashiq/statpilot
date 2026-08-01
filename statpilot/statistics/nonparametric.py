"""
Non-parametric statistical tests.

All functions return the same ``TestOutput`` namedtuple as their parametric
counterparts, so the rest of the pipeline (result objects, reports) does not
need to branch on test type.
"""

from __future__ import annotations

from scipy import stats

from statpilot.statistics.parametric import TestOutput, _sig_marker


def mann_whitney(a: list[float], b: list[float]) -> TestOutput:
    """
    Mann-Whitney U test for two independent samples.

    The non-parametric alternative to the independent t-test.  Tests whether
    one group tends to have larger values than the other (stochastic dominance).

    Parameters
    ----------
    a : list[float]
        Observations for group 1.
    b : list[float]
        Observations for group 2.

    Returns
    -------
    TestOutput
        Statistic is the U statistic; df is None (not applicable).

    Notes
    -----
    Uses ``scipy.stats.mannwhitneyu`` with ``alternative="two-sided"`` and
    ``method="auto"`` (exact for small n, asymptotic for large n).

    Examples
    --------
    >>> import numpy as np
    >>> rng = np.random.default_rng(0)
    >>> a = rng.exponential(1, 30).tolist()
    >>> b = rng.exponential(2, 30).tolist()
    >>> result = mann_whitney(a, b)
    >>> isinstance(result.statistic, float)
    True
    """
    result = stats.mannwhitneyu(a, b, alternative="two-sided", method="auto")
    return TestOutput(
        statistic=float(result.statistic),
        p_value=float(result.pvalue),
        significance=_sig_marker(float(result.pvalue)),
        df=None,
    )


def wilcoxon_signed_rank(a: list[float], b: list[float]) -> TestOutput:
    """
    Wilcoxon signed-rank test for two paired samples.

    The non-parametric alternative to the paired t-test.

    Parameters
    ----------
    a : list[float]
        Pre-treatment observations.
    b : list[float]
        Post-treatment observations.

    Returns
    -------
    TestOutput
        Statistic is the W statistic; df is None.

    Raises
    ------
    ValueError
        If ``a`` and ``b`` have different lengths.
    """
    if len(a) != len(b):
        raise ValueError(
            f"Wilcoxon signed-rank requires equal-length paired groups, got {len(a)} and {len(b)}."
        )
    result = stats.wilcoxon(a, b, alternative="two-sided")
    return TestOutput(
        statistic=float(result.statistic),
        p_value=float(result.pvalue),
        significance=_sig_marker(float(result.pvalue)),
        df=None,
    )


def kruskal_wallis(*groups: list[float]) -> TestOutput:
    """
    Kruskal-Wallis H test for three or more independent samples.

    The non-parametric alternative to one-way ANOVA.

    Parameters
    ----------
    *groups : list[float]
        Variable number of group observation lists.

    Returns
    -------
    TestOutput
        Statistic is the H statistic; df holds k-1 (between-groups df).

    Examples
    --------
    >>> import numpy as np
    >>> rng = np.random.default_rng(0)
    >>> g1 = rng.exponential(1, 20).tolist()
    >>> g2 = rng.exponential(3, 20).tolist()
    >>> g3 = rng.exponential(5, 20).tolist()
    >>> result = kruskal_wallis(g1, g2, g3)
    >>> result.p_value < 0.05
    True
    """
    result = stats.kruskal(*groups)
    k = len(groups)
    return TestOutput(
        statistic=float(result.statistic),
        p_value=float(result.pvalue),
        significance=_sig_marker(float(result.pvalue)),
        df=float(k - 1),
    )
