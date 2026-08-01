import matplotlib.pyplot as plt
import pandas as pd
import pytest

from statpilot import compare
from statpilot.datasets import load_iris


def test_compare_iris_two_groups():
    iris = load_iris()
    # Filter to 2 species
    subset = iris[iris["species"].isin(["setosa", "versicolor"])].copy()

    result = compare(subset, target="petal_length", group="species")

    # Assert test selection
    assert result.test_config.key in ("independent_ttest", "welch_ttest", "mann_whitney")
    assert result.test_output.p_value < 0.001

    # Assert outputs generate without error
    report = result.to_report()
    assert "# StatPilot Analysis Report" in report
    assert "petal_length" in report

    fig = result.plot(kind="boxplot")
    assert isinstance(fig, plt.Figure)
    plt.close(fig)


def test_compare_iris_three_groups():
    iris = load_iris()

    result = compare(iris, target="sepal_width", group="species")

    assert result.n_groups == 3
    assert result.test_config.key in ("one_way_anova", "kruskal_wallis")
    assert result.test_output.p_value < 0.05


def test_compare_summary_and_distribution_plot(sample_df):
    result = compare(sample_df, target="score", group="treatment")
    # Test summary execution
    result.summary()

    # Test distribution plot
    fig = result.plot(kind="distribution")
    assert isinstance(fig, plt.Figure)
    plt.close(fig)

    with pytest.raises(ValueError, match="Unknown plot kind"):
        result.plot(kind="invalid_kind")


def test_compare_paired_t_test_and_wilcoxon():
    # Normal paired data
    df_normal = pd.DataFrame(
        {
            "score": [10.0, 12.0, 14.0, 15.0, 11.0, 13.0, 15.0, 16.0],
            "treatment": ["A", "A", "A", "A", "B", "B", "B", "B"],
        }
    )
    res_paired = compare(df_normal, target="score", group="treatment", paired=True)
    assert res_paired.is_paired is True
    assert res_paired.test_config.key in ("paired_ttest", "wilcoxon")

    # Markdown report for paired
    report = res_paired.to_report()
    assert "StatPilot Analysis Report" in report


def test_compare_welch_ttest(normal_unequal_variance_two_groups):
    rows = []
    for g, vals in normal_unequal_variance_two_groups.items():
        for v in vals:
            rows.append({"score": v, "group": g})
    df = pd.DataFrame(rows)

    result = compare(df, target="score", group="group")
    assert result.test_config.key == "welch_ttest"
    assert result.to_report() is not None


def test_compare_kruskal_wallis(rng):
    # 3 non-normal (exponential) groups with n=30
    g1 = rng.exponential(scale=1.0, size=30).tolist()
    g2 = rng.exponential(scale=2.0, size=30).tolist()
    g3 = rng.exponential(scale=5.0, size=30).tolist()
    df = pd.DataFrame(
        {
            "score": g1 + g2 + g3,
            "group": ["A"] * 30 + ["B"] * 30 + ["C"] * 30,
        }
    )

    result = compare(df, target="score", group="group")
    assert result.test_config.key == "kruskal_wallis"
    assert result.effect_size.label == "Rank Eta-squared"
    report = result.to_report()
    assert "H statistic" in report or "Kruskal" in report


def test_compare_invalid_test_config_key():
    from unittest.mock import patch

    from statpilot.selector.engine import TestConfig

    df = pd.DataFrame({"score": [1, 2, 3, 4, 5, 6], "group": ["A", "A", "A", "B", "B", "B"]})
    invalid_cfg = TestConfig(name="Fake Test", key="non_existent_key")

    with patch("statpilot._compare.select_test", return_value=invalid_cfg):
        with pytest.raises(
            NotImplementedError, match="Test key 'non_existent_key' is not implemented"
        ):
            compare(df, target="score", group="group")


def test_compare_mann_whitney_and_wilcoxon(rng):
    # Non-normal 2 groups (exponential)
    g1 = rng.exponential(scale=1.0, size=30).tolist()
    g2 = rng.exponential(scale=3.0, size=30).tolist()
    df_unpaired = pd.DataFrame(
        {
            "score": g1 + g2,
            "group": ["A"] * 30 + ["B"] * 30,
        }
    )

    res_mw = compare(df_unpaired, target="score", group="group", paired=False)
    assert res_mw.test_config.key == "mann_whitney"
    report_mw = res_mw.to_report()
    assert "U statistic" in report_mw

    res_wilc = compare(df_unpaired, target="score", group="group", paired=True)
    assert res_wilc.test_config.key == "wilcoxon"
    report_wilc = res_wilc.to_report()
    assert "W statistic" in report_wilc


def test_compare_one_way_anova_report_label(normal_three_groups):
    rows = []
    for g, vals in normal_three_groups.items():
        for v in vals:
            rows.append({"score": v, "group": g})
    df = pd.DataFrame(rows)

    res_anova = compare(df, target="score", group="group")
    assert res_anova.test_config.key == "one_way_anova"
    report = res_anova.to_report()
    assert "F statistic" in report


def test_markdown_report_template_fallback():
    from unittest.mock import patch

    from statpilot.reports.markdown_report import _get_template_dir

    with patch("importlib.resources.files", side_effect=Exception("Package not installed")):
        path = _get_template_dir()
        assert path.exists()
