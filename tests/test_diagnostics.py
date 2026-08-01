"""
Unit tests for assumption checking diagnostics (normality and variance).
"""

from statpilot.diagnostics.normality import all_groups_normal, check_normality
from statpilot.diagnostics.variance import check_variance_homogeneity


def test_normality_pass(normal_two_groups):
    results = check_normality(normal_two_groups)
    assert len(results) == 2
    assert all_groups_normal(results) is True
    for res in results.values():
        assert res.p_value > 0.05
        assert res.is_normal is True


def test_normality_fail(nonnormal_two_groups):
    results = check_normality(nonnormal_two_groups)
    assert all_groups_normal(results) is False


def test_variance_pass(normal_two_groups):
    res = check_variance_homogeneity(normal_two_groups)
    assert res.is_homogeneous is True
    assert res.p_value > 0.05


def test_variance_fail(normal_unequal_variance_two_groups):
    res = check_variance_homogeneity(normal_unequal_variance_two_groups)
    assert res.is_homogeneous is False
    assert res.p_value <= 0.05


def test_normality_small_n_and_large_n(rng):
    # n < 3
    small_data = {"GroupA": [1.0, 2.0]}
    res_small = check_normality(small_data)
    assert res_small["GroupA"].is_normal is False
    assert res_small["GroupA"].warning is not None
    assert "only 2 observation(s)" in res_small["GroupA"].warning

    # n >= 50
    large_data = {"GroupB": rng.normal(0, 1, 55).tolist()}
    res_large = check_normality(large_data)
    assert res_large["GroupB"].warning is not None
    assert "large samples" in res_large["GroupB"].warning


def test_load_penguins():
    from statpilot.datasets import load_penguins

    df = load_penguins()
    assert not df.empty
    assert "bill_length_mm" in df.columns
