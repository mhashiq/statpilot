"""
Unit tests for data validation and preprocessing.
"""

import pytest

from statpilot.preprocessing.validate import validate
from statpilot.utils.exceptions import StatPilotValidationError


def test_validate_success(sample_df):
    meta = validate(sample_df, target="score", group="treatment")
    assert meta["n_groups"] == 2
    assert meta["groups"] == ["GroupA", "GroupB"]
    assert "GroupA" in meta["group_data"]


def test_validate_non_dataframe():
    with pytest.raises(StatPilotValidationError, match="must be a pandas DataFrame"):
        # We intentionally pass an invalid argument type to test the runtime type-check exception.
        validate({"score": [1, 2]}, target="score", group="treatment")  # type: ignore[arg-type]


def test_validate_missing_column(sample_df):
    with pytest.raises(StatPilotValidationError, match="not found in data"):
        validate(sample_df, target="nonexistent", group="treatment")


def test_validate_non_numeric_target(sample_df):
    sample_df["score"] = sample_df["score"].astype(str)
    with pytest.raises(StatPilotValidationError, match="must be numeric"):
        validate(sample_df, target="score", group="treatment")


def test_validate_nan_values(sample_df):
    sample_df.loc[0, "score"] = None
    with pytest.raises(StatPilotValidationError, match="contains 1 missing value"):
        validate(sample_df, target="score", group="treatment")


def test_validate_small_group_size(sample_df):
    # Take 2 observations from GroupA and 2 from GroupB
    df_small = sample_df.groupby("treatment").head(2).copy()
    with pytest.raises(StatPilotValidationError, match="fewer than 3 observations"):
        validate(df_small, target="score", group="treatment", min_group_size=3)


def test_validate_empty_dataframe():
    import pandas as pd

    df_empty = pd.DataFrame()
    with pytest.raises(StatPilotValidationError, match="empty DataFrame"):
        validate(df_empty, target="score", group="treatment")


def test_validate_group_nan_values(sample_df):
    sample_df.loc[0, "treatment"] = None
    with pytest.raises(StatPilotValidationError, match="missing value"):
        validate(sample_df, target="score", group="treatment")


def test_validate_min_groups(sample_df):
    df_one_group = sample_df[sample_df["treatment"] == "GroupA"].copy()
    with pytest.raises(StatPilotValidationError, match="At least 2 distinct groups are required"):
        validate(df_one_group, target="score", group="treatment")


def test_validate_max_groups(sample_df):
    import pandas as pd

    df_many = pd.DataFrame(
        {
            "score": list(range(10)),
            "treatment": [f"G{i}" for i in range(10)],
        }
    )
    with pytest.raises(StatPilotValidationError, match="exceeds the maximum"):
        validate(df_many, target="score", group="treatment", max_groups=5)


def test_validate_paired_unequal_sizes(sample_df):
    # Drop one row from GroupA so sizes are 29 vs 30
    df_unequal = sample_df.iloc[1:].copy()
    with pytest.raises(
        StatPilotValidationError, match="Paired analysis requires equal sample sizes"
    ):
        validate(df_unequal, target="score", group="treatment", paired=True)
