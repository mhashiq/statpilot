"""
Visualization functions for StatPilot results.

All functions return matplotlib Figure objects so they can be displayed
in Jupyter notebooks, saved to disk, or embedded in reports without
coupling to any particular display backend.
"""

from __future__ import annotations

from typing import Any, cast

import matplotlib.pyplot as plt
import matplotlib.ticker as ticker
import numpy as np
import pandas as pd
import seaborn as sns
from matplotlib.figure import Figure

# Use a clean, publication-friendly style
sns.set_theme(style="whitegrid", palette="muted")


def boxplot_with_points(
    data: pd.DataFrame,
    target: str,
    group: str,
    title: str | None = None,
    figsize: tuple[float, float] = (7, 5),
) -> Figure:
    """
    Grouped boxplot with individual data points overlaid (strip plot).

    Shows the full distribution alongside median and IQR, which is
    preferred over a bar chart for communicating variability.

    Parameters
    ----------
    data : pandas.DataFrame
        Input data.
    target : str
        Continuous outcome column (y-axis).
    group : str
        Grouping column (x-axis / hue).
    title : str, optional
        Plot title.  Defaults to ``"<group> vs <target>"``.
    figsize : tuple[float, float], default (7, 5)
        Figure size in inches.

    Returns
    -------
    matplotlib.figure.Figure

    Examples
    --------
    >>> import seaborn as sns
    >>> from statpilot.visualization import boxplot_with_points
    >>> iris = sns.load_dataset("iris")
    >>> fig = boxplot_with_points(iris, target="petal_length", group="species")
    """
    fig, ax = plt.subplots(figsize=figsize)

    sns.boxplot(
        data=data,
        x=group,
        y=target,
        hue=group,
        legend=False,
        ax=cast(Any, ax),
        fliersize=0,  # hide fliers — shown by strip plot
        width=0.5,
        linewidth=1.5,
    )
    sns.stripplot(
        data=data,
        x=group,
        y=target,
        ax=cast(Any, ax),
        size=4,
        alpha=0.6,
        jitter=True,
        color="black",
    )

    ax.set_xlabel(group, fontsize=12)
    ax.set_ylabel(target, fontsize=12)
    ax.set_title(title or f"{group} vs {target}", fontsize=14, fontweight="bold")
    ax.yaxis.set_major_formatter(ticker.FormatStrFormatter("%.2f"))

    fig.tight_layout()
    return fig


def distribution_plot(
    group_data: dict[str, list[float]],
    target_label: str = "Value",
    title: str | None = None,
    figsize: tuple[float, float] = (7, 5),
) -> Figure:
    """
    KDE distribution plot with one curve per group.

    Useful for visually checking the normality assumption and comparing
    group shapes.

    Parameters
    ----------
    group_data : dict[str, list[float]]
        Mapping of group label → observations.
    target_label : str, default ``"Value"``
        x-axis label.
    title : str, optional
        Plot title.
    figsize : tuple[float, float], default (7, 5)

    Returns
    -------
    matplotlib.figure.Figure
    """
    fig, ax = plt.subplots(figsize=figsize)

    palette = sns.color_palette("muted", n_colors=len(group_data))
    for (label, values), color in zip(group_data.items(), palette, strict=False):
        arr = np.asarray(values, dtype=float)
        sns.kdeplot(x=arr, ax=cast(Any, ax), label=label, fill=True, alpha=0.3, color=color)

    ax.set_xlabel(target_label, fontsize=12)
    ax.set_ylabel("Density", fontsize=12)
    ax.set_title(title or "Distribution by Group", fontsize=14, fontweight="bold")
    ax.legend(title="Group", fontsize=10)

    fig.tight_layout()
    return fig
