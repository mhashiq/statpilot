"""statpilot.statistics — Parametric and non-parametric test implementations."""

from statpilot.statistics.nonparametric import (
    kruskal_wallis,
    mann_whitney,
    wilcoxon_signed_rank,
)
from statpilot.statistics.parametric import (
    TestOutput,
    independent_ttest,
    one_way_anova,
    paired_ttest,
    welch_ttest,
)

__all__ = [
    # Shared type
    "TestOutput",
    # Parametric
    "independent_ttest",
    "welch_ttest",
    "paired_ttest",
    "one_way_anova",
    # Non-parametric
    "mann_whitney",
    "wilcoxon_signed_rank",
    "kruskal_wallis",
]
