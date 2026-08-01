"""
Unit tests for statistical test wrappers and effect sizes.
"""

from scipy import stats

from statpilot.effectsize.cohens import cohens_d, rank_biserial_r
from statpilot.statistics.nonparametric import mann_whitney
from statpilot.statistics.parametric import independent_ttest, one_way_anova, welch_ttest


def test_independent_ttest(normal_two_groups):
    g1, g2 = normal_two_groups["GroupA"], normal_two_groups["GroupB"]
    res = independent_ttest(g1, g2)
    expected = stats.ttest_ind(g1, g2, equal_var=True)
    assert res.statistic == float(expected.statistic)
    assert res.p_value == float(expected.pvalue)


def test_welch_ttest(normal_unequal_variance_two_groups):
    g1, g2 = (
        normal_unequal_variance_two_groups["GroupA"],
        normal_unequal_variance_two_groups["GroupB"],
    )
    res = welch_ttest(g1, g2)
    expected = stats.ttest_ind(g1, g2, equal_var=False)
    assert res.statistic == float(expected.statistic)
    assert res.p_value == float(expected.pvalue)


def test_one_way_anova(normal_three_groups):
    g1, g2, g3 = (
        normal_three_groups["GroupA"],
        normal_three_groups["GroupB"],
        normal_three_groups["GroupC"],
    )
    res = one_way_anova(g1, g2, g3)
    expected = stats.f_oneway(g1, g2, g3)
    assert res.statistic == float(expected.statistic)
    assert res.p_value == float(expected.pvalue)


def test_cohens_d():
    res = cohens_d([1, 2, 3, 4, 5], [1, 2, 3, 4, 5])
    assert res.value == 0.0
    assert res.interpretation == "negligible"

    res_large = cohens_d([1, 2, 3], [10, 11, 12])
    assert res_large.interpretation == "large"


def assert_cohens_d():
    res = cohens_d([1, 2, 3, 4, 5], [1, 2, 3, 4, 5])
    assert res.value == 0.0
    assert res.interpretation == "negligible"

    res_large = cohens_d([1, 2, 3], [10, 11, 12])
    assert res_large.interpretation == "large"


def test_rank_biserial_r(nonnormal_two_groups):
    g1, g2 = nonnormal_two_groups["GroupA"], nonnormal_two_groups["GroupB"]
    res = mann_whitney(g1, g2)
    r_res = rank_biserial_r(g1, g2, res.statistic)
    assert -1.0 <= r_res.value <= 1.0


def test_paired_ttest_and_wilcoxon():
    import pytest

    from statpilot.statistics.nonparametric import wilcoxon_signed_rank
    from statpilot.statistics.parametric import paired_ttest

    g1 = [1.0, 2.0, 3.0, 4.0]
    g2 = [2.0, 3.0, 5.0, 6.0]
    p_res = paired_ttest(g1, g2)
    assert p_res.df == 3.0

    w_res = wilcoxon_signed_rank(g1, g2)
    assert w_res.p_value < 1.0

    with pytest.raises(ValueError, match="equal-length"):
        paired_ttest([1, 2], [1, 2, 3])

    with pytest.raises(ValueError, match="equal-length"):
        wilcoxon_signed_rank([1, 2], [1, 2, 3])


def test_kruskal_wallis():
    from statpilot.statistics.nonparametric import kruskal_wallis

    g1 = [1.0, 2.0, 3.0]
    g2 = [4.0, 5.0, 6.0]
    g3 = [7.0, 8.0, 9.0]
    res = kruskal_wallis(g1, g2, g3)
    assert res.df == 2.0
    assert res.p_value < 0.05


def test_eta_squared_anova():
    from statpilot.effectsize.cohens import eta_squared_anova

    assert eta_squared_anova(0.5, 100.0).interpretation == "negligible"
    assert eta_squared_anova(3.0, 100.0).interpretation == "small"
    assert eta_squared_anova(10.0, 100.0).interpretation == "medium"
    assert eta_squared_anova(25.0, 100.0).interpretation == "large"


def test_cohens_d_interpretations():
    from statpilot.effectsize.cohens import cohens_d

    assert cohens_d([1, 2], [1, 2]).value == 0.0
    assert cohens_d([1, 2, 3], [1.1, 2.1, 3.1]).interpretation == "negligible"
    assert cohens_d([1, 2, 3, 4], [2, 3, 4, 5]).interpretation in ("medium", "small", "large")


def test_sig_markers():
    from statpilot.statistics.parametric import _sig_marker

    assert _sig_marker(0.0001) == "***"
    assert _sig_marker(0.005) == "**"
    assert _sig_marker(0.03) == "*"
    assert _sig_marker(0.2) == "ns"
