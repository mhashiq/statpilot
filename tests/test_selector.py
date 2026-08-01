"""
Unit tests for the decision engine selector module.
"""

import pytest

from statpilot.selector.engine import select_test


def test_two_groups_normal_equal_variance():
    cfg = select_test(n_groups=2, is_paired=False, all_normal=True, variance_homogeneous=True)
    assert cfg.key == "independent_ttest"
    assert cfg.name == "Independent t-test"
    assert cfg.is_parametric is True


def test_two_groups_normal_unequal_variance():
    cfg = select_test(n_groups=2, is_paired=False, all_normal=True, variance_homogeneous=False)
    assert cfg.key == "welch_ttest"
    assert cfg.name == "Welch's t-test"
    assert cfg.is_parametric is True


def test_two_groups_non_normal():
    cfg = select_test(n_groups=2, is_paired=False, all_normal=False, variance_homogeneous=True)
    assert cfg.key == "mann_whitney"
    assert cfg.name == "Mann-Whitney U test"
    assert cfg.is_parametric is False


def test_two_groups_paired_normal():
    cfg = select_test(n_groups=2, is_paired=True, all_normal=True, variance_homogeneous=True)
    assert cfg.key == "paired_ttest"
    assert cfg.name == "Paired t-test"


def test_two_groups_paired_non_normal():
    cfg = select_test(n_groups=2, is_paired=True, all_normal=False, variance_homogeneous=True)
    assert cfg.key == "wilcoxon"
    assert cfg.name == "Wilcoxon signed-rank test"


def test_multi_group_normal_homogeneous():
    cfg = select_test(n_groups=3, is_paired=False, all_normal=True, variance_homogeneous=True)
    assert cfg.key == "one_way_anova"
    assert cfg.name == "One-way ANOVA"
    assert cfg.requires_posthoc is True


def test_multi_group_non_normal():
    cfg = select_test(n_groups=3, is_paired=False, all_normal=False, variance_homogeneous=True)
    assert cfg.key == "kruskal_wallis"
    assert cfg.name == "Kruskal-Wallis test"


def test_multi_group_non_normal_and_heterogeneous():
    cfg = select_test(n_groups=3, is_paired=False, all_normal=False, variance_homogeneous=False)
    assert cfg.key == "kruskal_wallis"
    assert any(
        "normality failed" in s and "variance equality failed" in s for s in cfg.explanation_steps
    )


def test_invalid_n_groups():
    with pytest.raises(ValueError, match="n_groups must be >= 2"):
        select_test(n_groups=1, is_paired=False, all_normal=True, variance_homogeneous=True)
