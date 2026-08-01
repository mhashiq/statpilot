"""
The StatPilot decision engine.

``select_test()`` is a pure function: given the structural properties of the
data (number of groups, pairing, normality, variance homogeneity) it returns
a ``TestConfig`` describing exactly which test to run and why.

Keeping the decision logic separate from data-access and scipy calls means it
can be tested exhaustively with synthetic boolean inputs — no DataFrames needed.

Decision tree
-------------
::

    n_groups == 2:
        is_paired:
            all_normal → Paired t-test
            else       → Wilcoxon signed-rank
        not paired:
            all_normal and variance_homogeneous → Independent t-test
            all_normal and not homogeneous      → Welch's t-test
            not all_normal                      → Mann-Whitney U
    n_groups > 2:
        all_normal and variance_homogeneous → One-way ANOVA
        else                                → Kruskal-Wallis
"""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class TestConfig:
    """
    Specification of the test chosen by the decision engine.

    Attributes
    ----------
    name : str
        Human-readable test name (e.g., ``"Independent t-test"``).
    key : str
        Machine-readable key used to dispatch to the correct function
        (e.g., ``"independent_ttest"``).
    explanation_steps : list[str]
        Ordered list of plain-language sentences describing why this test
        was chosen.  Displayed when ``explain=True``.
    is_parametric : bool
        True for parametric tests, False for non-parametric.
    requires_posthoc : bool
        True if a post-hoc test should follow (e.g., ANOVA → Tukey HSD).
    effect_size_label : str
        Which effect size measure is appropriate (e.g., ``"Cohen's d"``).
    """

    name: str
    key: str
    explanation_steps: list[str] = field(default_factory=list)
    is_parametric: bool = True
    requires_posthoc: bool = False
    effect_size_label: str = "Cohen's d"


def select_test(
    n_groups: int,
    is_paired: bool,
    all_normal: bool,
    variance_homogeneous: bool,
) -> TestConfig:
    """
    Select the appropriate statistical test based on data properties.

    This is a **pure function** — it reads no data and calls no scipy
    functions.  All decisions are based on the four boolean/integer inputs.

    Parameters
    ----------
    n_groups : int
        Number of distinct groups in the data.  Must be >= 2.
    is_paired : bool
        True for repeated-measures / paired data.
    all_normal : bool
        True if all groups passed the normality check (Shapiro-Wilk).
    variance_homogeneous : bool
        True if Levene's test did not reject equal variances.
        Only used when ``n_groups >= 2`` and ``all_normal=True``.

    Returns
    -------
    TestConfig
        The selected test's name, dispatch key, explanation, and metadata.

    Raises
    ------
    ValueError
        If ``n_groups < 2``.

    Examples
    --------
    >>> cfg = select_test(n_groups=2, is_paired=False, all_normal=True, variance_homogeneous=True)
    >>> cfg.key
    'independent_ttest'

    >>> cfg = select_test(n_groups=2, is_paired=False, all_normal=False, variance_homogeneous=True)
    >>> cfg.key
    'mann_whitney'

    >>> cfg = select_test(n_groups=3, is_paired=False, all_normal=True, variance_homogeneous=True)
    >>> cfg.key
    'one_way_anova'
    """
    if n_groups < 2:
        raise ValueError(f"n_groups must be >= 2, got {n_groups}.")

    if n_groups == 2:
        return _select_two_group(
            is_paired=is_paired,
            all_normal=all_normal,
            variance_homogeneous=variance_homogeneous,
        )
    else:
        return _select_multi_group(
            all_normal=all_normal,
            variance_homogeneous=variance_homogeneous,
        )


# ---------------------------------------------------------------------------
# Internal helpers
# ---------------------------------------------------------------------------


def _select_two_group(
    is_paired: bool,
    all_normal: bool,
    variance_homogeneous: bool,
) -> TestConfig:
    """Route two-group comparisons."""

    if is_paired:
        if all_normal:
            return TestConfig(
                name="Paired t-test",
                key="paired_ttest",
                is_parametric=True,
                effect_size_label="Cohen's d",
                explanation_steps=[
                    "2 groups detected.",
                    "Data are paired / repeated-measures.",
                    "Normality assumption: passed (Shapiro-Wilk, α=0.05).",
                    "→ Paired t-test is appropriate for paired normal data.",
                ],
            )
        else:
            return TestConfig(
                name="Wilcoxon signed-rank test",
                key="wilcoxon",
                is_parametric=False,
                effect_size_label="Rank-biserial r",
                explanation_steps=[
                    "2 groups detected.",
                    "Data are paired / repeated-measures.",
                    "Normality assumption: failed (Shapiro-Wilk, α=0.05).",
                    "→ Wilcoxon signed-rank is the non-parametric alternative for paired data.",
                ],
            )

    # Unpaired two-group
    if all_normal:
        if variance_homogeneous:
            return TestConfig(
                name="Independent t-test",
                key="independent_ttest",
                is_parametric=True,
                effect_size_label="Cohen's d",
                explanation_steps=[
                    "2 independent groups detected.",
                    "Normality assumption: passed (Shapiro-Wilk, α=0.05).",
                    "Variance equality assumption: passed (Levene, α=0.05).",
                    "→ Independent samples t-test is appropriate.",
                ],
            )
        else:
            return TestConfig(
                name="Welch's t-test",
                key="welch_ttest",
                is_parametric=True,
                effect_size_label="Cohen's d",
                explanation_steps=[
                    "2 independent groups detected.",
                    "Normality assumption: passed (Shapiro-Wilk, α=0.05).",
                    "Variance equality assumption: failed (Levene, α=0.05) — "
                    "groups have unequal variances.",
                    "→ Welch's t-test is used instead of the standard t-test "
                    "because it does not assume equal variances.",
                ],
            )
    else:
        return TestConfig(
            name="Mann-Whitney U test",
            key="mann_whitney",
            is_parametric=False,
            effect_size_label="Rank-biserial r",
            explanation_steps=[
                "2 independent groups detected.",
                "Normality assumption: failed (Shapiro-Wilk, α=0.05) for at least one group.",
                "→ Mann-Whitney U is the non-parametric alternative for "
                "two independent groups when normality cannot be assumed.",
            ],
        )


def _select_multi_group(
    all_normal: bool,
    variance_homogeneous: bool,
) -> TestConfig:
    """Route 3+ group comparisons."""

    if all_normal and variance_homogeneous:
        return TestConfig(
            name="One-way ANOVA",
            key="one_way_anova",
            is_parametric=True,
            requires_posthoc=True,
            effect_size_label="Eta-squared (η²)",
            explanation_steps=[
                "3 or more independent groups detected.",
                "Normality assumption: passed in all groups (Shapiro-Wilk, α=0.05).",
                "Variance equality assumption: passed (Levene, α=0.05).",
                "→ One-way ANOVA is appropriate.",
                "→ Post-hoc pairwise comparisons will use Tukey HSD.",
            ],
        )
    else:
        reasons = []
        if not all_normal:
            reasons.append("normality failed in at least one group")
        if not variance_homogeneous:
            reasons.append("variance equality failed (Levene)")
        reason_str = "; ".join(reasons)

        return TestConfig(
            name="Kruskal-Wallis test",
            key="kruskal_wallis",
            is_parametric=False,
            requires_posthoc=True,
            effect_size_label="Eta-squared (rank-based)",
            explanation_steps=[
                "3 or more independent groups detected.",
                f"Parametric assumptions not met ({reason_str}).",
                "→ Kruskal-Wallis is the non-parametric alternative to one-way ANOVA.",
                "→ Post-hoc pairwise comparisons will use Dunn's test.",
            ],
        )
