"""
Input validation for StatPilot.

Validates DataFrames before the analysis pipeline runs, providing
clear, actionable error messages rather than cryptic downstream failures.
"""

from __future__ import annotations

from typing import TypedDict

import pandas as pd

from statpilot.utils.exceptions import StatPilotValidationError


class ValidationMetadata(TypedDict):
    groups: list[str]
    group_data: dict[str, list[float]]
    n_groups: int


def validate(
    data: pd.DataFrame,
    target: str,
    group: str,
    *,
    paired: bool = False,
    min_group_size: int = 3,
    min_groups: int = 2,
    max_groups: int = 20,
) -> ValidationMetadata:
    """
    Validate a DataFrame for compatibility with StatPilot's analysis pipeline.

    Checks are run in dependency order so the earliest failure produces the
    most actionable error message.

    Parameters
    ----------
    data : pandas.DataFrame
        Input data.
    target : str
        Name of the continuous outcome column.
    group : str
        Name of the grouping column.
    min_group_size : int, default 3
        Minimum number of observations required per group.
    min_groups : int, default 2
        Minimum number of distinct groups required.
    max_groups : int, default 20
        Maximum number of distinct groups allowed (guards against misuse).

    Returns
    -------
    dict
        Validated metadata: ``{"groups": list, "group_data": dict, "n_groups": int}``.

    Raises
    ------
    StatPilotValidationError
        If any validation check fails.

    Examples
    --------
    >>> import pandas as pd
    >>> from statpilot.preprocessing import validate
    >>> df = pd.DataFrame({"score": [1, 2, 3, 4], "group": ["A", "A", "B", "B"]})
    >>> meta = validate(df, target="score", group="group")
    >>> meta["n_groups"]
    2
    """
    if not isinstance(data, pd.DataFrame):
        raise StatPilotValidationError(
            f"'data' must be a pandas DataFrame, got {type(data).__name__}."
        )

    if data.empty:
        raise StatPilotValidationError("'data' is an empty DataFrame.")

    # Column presence
    missing = [c for c in (target, group) if c not in data.columns]
    if missing:
        available = list(data.columns)
        raise StatPilotValidationError(
            f"Column(s) {missing!r} not found in data. Available columns: {available}"
        )

    # Target dtype — must be numeric
    if not pd.api.types.is_numeric_dtype(data[target]):
        raise StatPilotValidationError(
            f"Target column '{target}' must be numeric (int or float), "
            f"got dtype '{data[target].dtype}'. "
            "If your outcome is categorical, StatPilot does not currently support it."
        )

    # Missing values in target
    n_missing_target = data[target].isna().sum()
    if n_missing_target > 0:
        raise StatPilotValidationError(
            f"Target column '{target}' contains {n_missing_target} missing value(s). "
            "Please drop or impute them before running StatPilot."
        )

    # Missing values in group
    n_missing_group = data[group].isna().sum()
    if n_missing_group > 0:
        raise StatPilotValidationError(
            f"Group column '{group}' contains {n_missing_group} missing value(s). "
            "Please drop rows with missing group labels before running StatPilot."
        )

    # Group counts
    groups = sorted(data[group].unique().tolist())
    n_groups = len(groups)

    if n_groups < min_groups:
        raise StatPilotValidationError(
            f"At least {min_groups} distinct groups are required, "
            f"but '{group}' has only {n_groups}: {groups}."
        )

    if n_groups > max_groups:
        raise StatPilotValidationError(
            f"'{group}' has {n_groups} distinct values, which exceeds the maximum "
            f"of {max_groups}. Is '{group}' really a grouping variable? "
            "If so, consider collapsing rare categories."
        )

    # Per-group size
    group_data: dict[str, list[float]] = {}
    too_small = []
    for g in groups:
        vals = data.loc[data[group] == g, target].tolist()
        group_data[str(g)] = vals
        if len(vals) < min_group_size:
            too_small.append((g, len(vals)))

    if too_small:
        details = ", ".join(f"'{g}' (n={n})" for g, n in too_small)
        raise StatPilotValidationError(
            f"The following groups have fewer than {min_group_size} observations: "
            f"{details}. Increase sample size or merge small groups."
        )

    if paired:
        group_sizes = {g: len(vals) for g, vals in group_data.items()}
        unique_sizes = set(group_sizes.values())
        if len(unique_sizes) > 1:
            details = ", ".join(f"'{g}' (n={n})" for g, n in group_sizes.items())
            raise StatPilotValidationError(
                f"Paired analysis requires equal sample sizes across all groups, "
                f"but found unequal group sizes: {details}."
            )

    return {
        "groups": [str(g) for g in groups],
        "group_data": group_data,
        "n_groups": n_groups,
    }
