"""
StatPilot result object.

Holds the results of an automated statistical analysis and exposes methods for
displaying summary tables, plotting distributions, and generating reports.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import pandas as pd
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from statpilot.diagnostics.normality import NormalityResult
from statpilot.diagnostics.variance import VarianceResult
from statpilot.effectsize.cohens import EffectSizeResult
from statpilot.reports.markdown_report import generate_markdown
from statpilot.selector.engine import TestConfig
from statpilot.statistics.parametric import TestOutput
from statpilot.visualization.plots import boxplot_with_points, distribution_plot


@dataclass
class StatPilotResult:
    """
    Container for the output of ``compare()``.

    Attributes
    ----------
    data : pandas.DataFrame
        Input data analysed.
    target : str
        Target/outcome column name.
    group : str
        Group/predictor column name.
    n_groups : int
        Number of groups.
    is_paired : bool
        Whether data were paired.
    normality_results : dict[str, NormalityResult]
        Shapiro-Wilk normality test per group.
    all_normal : bool
        True if all groups passed normality.
    variance_result : VarianceResult
        Levene's variance homogeneity test result.
    test_config : TestConfig
        Decision engine output.
    test_output : TestOutput
        Statistical test results (statistic, p-value, df, etc.).
    effect_size : EffectSizeResult
        Effect size calculation result.
    explain : bool, default True
        Whether plain-language decision explanations are enabled.
    alpha : float, default 0.05
        Significance level.
    """

    data: pd.DataFrame
    target: str
    group: str
    n_groups: int
    is_paired: bool
    normality_results: dict[str, NormalityResult]
    all_normal: bool
    variance_result: VarianceResult
    test_config: TestConfig
    test_output: TestOutput
    effect_size: EffectSizeResult
    explain: bool = True
    alpha: float = 0.05

    def summary(self) -> None:
        """
        Print a rich, formatted summary of the analysis to the terminal.
        """
        console = Console()

        # Header panel
        title = f"StatPilot Analysis: [bold cyan]{self.target}[/bold cyan] by [bold cyan]{self.group}[/bold cyan]"

        # Summary table
        table = Table(title=title, show_header=True, header_style="bold magenta")
        table.add_column("Property", style="dim")
        table.add_column("Value")

        table.add_row("Test Selected", f"[bold]{self.test_config.name}[/bold]")
        table.add_row("Statistic", f"{self.test_output.statistic:.4f}")
        if self.test_output.df is not None:
            table.add_row("Degrees of Freedom", f"{self.test_output.df:.2f}")

        p_color = "green" if self.test_output.p_value < self.alpha else "red"
        table.add_row(
            "p-value",
            f"[{p_color}]{self.test_output.p_value:.4f} ({self.test_output.significance})[/{p_color}]",
        )
        table.add_row(
            "Effect Size",
            f"{self.effect_size.label} = {self.effect_size.value:.4f} ({self.effect_size.interpretation})",
        )

        console.print(table)

        # Explanation section
        if self.explain and self.test_config.explanation_steps:
            exp_text = "\n".join(f"  • {step}" for step in self.test_config.explanation_steps)
            console.print(
                Panel(
                    exp_text,
                    title="[bold yellow]Why this test?[/bold yellow]",
                    border_style="yellow",
                )
            )

    def plot(self, kind: str = "boxplot") -> Any:
        """
        Generate visualization plot for the analysis.

        Parameters
        ----------
        kind : {'boxplot', 'distribution'}, default 'boxplot'
            Type of plot to generate.

        Returns
        -------
        matplotlib.figure.Figure
        """
        if kind == "boxplot":
            return boxplot_with_points(self.data, self.target, self.group)
        elif kind == "distribution":
            group_data = {
                str(g): self.data.loc[self.data[self.group] == g, self.target].tolist()
                for g in self.data[self.group].unique()
            }
            return distribution_plot(group_data, target_label=self.target)
        else:
            raise ValueError(f"Unknown plot kind '{kind}'. Expected 'boxplot' or 'distribution'.")

    def to_report(self) -> str:
        """
        Generate publication-ready Markdown report.

        Returns
        -------
        str
            Rendered markdown report string.
        """
        group_ns = {
            g: len(self.data[self.data[self.group] == g]) for g in self.data[self.group].unique()
        }

        # Map stat label
        stat_label = "t statistic"
        if "ANOVA" in self.test_config.name:
            stat_label = "F statistic"
        elif "Mann-Whitney" in self.test_config.name:
            stat_label = "U statistic"
        elif "Wilcoxon" in self.test_config.name:
            stat_label = "W statistic"
        elif "Kruskal" in self.test_config.name:
            stat_label = "H statistic"

        from statpilot import __version__

        return generate_markdown(
            version=__version__,
            groups=[str(g) for g in self.data[self.group].unique()],
            target=self.target,
            group_ns=group_ns,
            normality=self.normality_results,
            variance=self.variance_result,
            test_name=self.test_config.name,
            explanation_steps=self.test_config.explanation_steps,
            stat_label=stat_label,
            statistic=self.test_output.statistic,
            df=self.test_output.df,
            p_value=self.test_output.p_value,
            significance=self.test_output.significance,
            effect_label=self.effect_size.label,
            effect_value=self.effect_size.value,
            effect_interpretation=self.effect_size.interpretation,
            n_groups=self.n_groups,
            is_paired=self.is_paired,
            total_n=len(self.data),
            alpha=self.alpha,
            explain=self.explain,
        )
