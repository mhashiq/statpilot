"""
Core compare() function orchestrating the end-to-end StatPilot pipeline.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from statpilot._result import StatPilotResult
from statpilot.diagnostics.normality import all_groups_normal, check_normality
from statpilot.diagnostics.variance import check_variance_homogeneity
from statpilot.effectsize.cohens import (
    EffectSizeResult,
    cohens_d,
    eta_squared_anova,
    rank_biserial_r,
)
from statpilot.preprocessing.validate import validate
from statpilot.selector.engine import select_test
from statpilot.statistics import (
    independent_ttest,
    kruskal_wallis,
    mann_whitney,
    one_way_anova,
    paired_ttest,
    welch_ttest,
    wilcoxon_signed_rank,
)


def compare(
    data: pd.DataFrame,
    target: str,
    group: str,
    paired: bool = False,
    explain: bool = True,
    alpha: float = 0.05,
) -> StatPilotResult:
    """
    Automatically select and execute the appropriate statistical test for group comparison.
    """
    # 1. Preprocessing & Validation
    validated_meta = validate(data, target, group, paired=paired)
    groups = validated_meta["groups"]
    group_data = validated_meta["group_data"]
    n_groups = validated_meta["n_groups"]

    # 2. Assumption Diagnostics
    normality_results = check_normality(group_data, alpha=alpha)
    is_all_normal = all_groups_normal(normality_results)
    variance_res = check_variance_homogeneity(group_data, alpha=alpha)

    # 3. Decision Engine Selection
    test_cfg = select_test(
        n_groups=n_groups,
        is_paired=paired,
        all_normal=is_all_normal,
        variance_homogeneous=variance_res.is_homogeneous,
    )

    # 4. Statistical Test Dispatch
    group_vals = [group_data[g] for g in groups]

    if test_cfg.key == "independent_ttest":
        test_out = independent_ttest(group_vals[0], group_vals[1])
        eff_size = cohens_d(group_vals[0], group_vals[1])
    elif test_cfg.key == "welch_ttest":
        test_out = welch_ttest(group_vals[0], group_vals[1])
        eff_size = cohens_d(group_vals[0], group_vals[1])
    elif test_cfg.key == "paired_ttest":
        test_out = paired_ttest(group_vals[0], group_vals[1])
        eff_size = cohens_d(group_vals[0], group_vals[1])
    elif test_cfg.key == "mann_whitney":
        test_out = mann_whitney(group_vals[0], group_vals[1])
        eff_size = rank_biserial_r(group_vals[0], group_vals[1], test_out.statistic)
    elif test_cfg.key == "wilcoxon":
        test_out = wilcoxon_signed_rank(group_vals[0], group_vals[1])
        eff_size = rank_biserial_r(group_vals[0], group_vals[1], test_out.statistic)
    elif test_cfg.key == "one_way_anova":
        test_out = one_way_anova(*group_vals)
        all_vals = np.concatenate([np.asarray(g, dtype=float) for g in group_vals])
        grand_mean = float(np.mean(all_vals))
        ss_between = float(sum(len(g) * (np.mean(g) - grand_mean) ** 2 for g in group_vals))
        ss_total = float(sum((x - grand_mean) ** 2 for x in all_vals))
        eff_size = eta_squared_anova(ss_between, ss_total)
    elif test_cfg.key == "kruskal_wallis":
        test_out = kruskal_wallis(*group_vals)
        n_total = sum(len(g) for g in group_vals)
        eta2_rank = (
            (test_out.statistic - n_groups + 1) / (n_total - n_groups)
            if n_total > n_groups
            else 0.0
        )
        eta2_rank = max(0.0, min(1.0, eta2_rank))
        if eta2_rank < 0.01:
            interp = "negligible"
        elif eta2_rank < 0.06:
            interp = "small"
        elif eta2_rank < 0.14:
            interp = "medium"
        else:
            interp = "large"
        eff_size = EffectSizeResult("Rank Eta-squared", round(eta2_rank, 4), interp)
    else:
        raise NotImplementedError(f"Test key '{test_cfg.key}' is not implemented.")

    # 5. Assemble Result
    return StatPilotResult(
        data=data,
        target=target,
        group=group,
        n_groups=n_groups,
        is_paired=paired,
        normality_results=normality_results,
        all_normal=is_all_normal,
        variance_result=variance_res,
        test_config=test_cfg,
        test_output=test_out,
        effect_size=eff_size,
        explain=explain,
        alpha=alpha,
    )
