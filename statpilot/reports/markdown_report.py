"""
Markdown report generation using Jinja2.
"""

from __future__ import annotations

import importlib.resources
from datetime import datetime
from pathlib import Path

from jinja2 import Environment, FileSystemLoader, StrictUndefined


def _get_template_dir() -> Path:
    """Return the path to the package templates directory."""
    # Works whether the package is installed or run from source
    try:
        ref = importlib.resources.files("statpilot") / "templates"
        return Path(str(ref))
    except Exception:
        return Path(__file__).parent.parent / "templates"


def generate_markdown(
    *,
    version: str,
    groups: list[str],
    target: str,
    group_ns: dict[str, int],
    normality: object,
    variance: object,
    test_name: str,
    explanation_steps: list[str],
    stat_label: str,
    statistic: float,
    df: float | None,
    p_value: float,
    significance: str,
    effect_label: str,
    effect_value: float,
    effect_interpretation: str,
    n_groups: int,
    is_paired: bool,
    total_n: int,
    alpha: float = 0.05,
    explain: bool = True,
) -> str:
    """
    Render the Markdown report from the Jinja2 template.

    Parameters
    ----------
    All parameters correspond to template variables in ``report.md.j2``.
    See the template file for the full schema.

    Returns
    -------
    str
        Rendered Markdown report.
    """
    template_dir = _get_template_dir()
    env = Environment(
        loader=FileSystemLoader(str(template_dir)),
        undefined=StrictUndefined,
        trim_blocks=True,
        lstrip_blocks=True,
    )
    template = env.get_template("report.md.j2")

    return template.render(
        version=version,
        timestamp=datetime.now().strftime("%Y-%m-%d %H:%M"),
        groups=groups,
        target=target,
        group_ns=group_ns,
        normality=normality,
        variance=variance,
        test_name=test_name,
        explanation_steps=explanation_steps,
        stat_label=stat_label,
        statistic=statistic,
        df=df,
        p_value=p_value,
        significance=significance,
        effect_label=effect_label,
        effect_value=effect_value,
        effect_interpretation=effect_interpretation,
        n_groups=n_groups,
        is_paired=is_paired,
        total_n=total_n,
        alpha=alpha,
        explain=explain,
        none=None,  # Jinja2 doesn't have None — expose it for template conditionals
    )
