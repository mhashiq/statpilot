"""
Command-line interface for StatPilot.
"""

from __future__ import annotations

from pathlib import Path

import click
import pandas as pd

from statpilot._compare import compare


@click.group()
@click.version_option(package_name="statpilot")
def main() -> None:
    """StatPilot CLI — Automated statistical analysis tool."""
    pass


@main.command(name="compare")
@click.option(
    "--data", "-d", type=click.Path(exists=True), required=True, help="Path to input CSV file."
)
@click.option("--target", "-t", required=True, help="Continuous target/outcome column name.")
@click.option("--group", "-g", required=True, help="Categorical grouping column name.")
@click.option(
    "--paired", is_flag=True, default=False, help="Flag if data are paired/repeated measures."
)
@click.option("--report", "-r", type=click.Path(), help="Path to output Markdown report file.")
@click.option("--quiet", is_flag=True, default=False, help="Suppress terminal summary output.")
def compare_cmd(
    data: str, target: str, group: str, paired: bool, report: str | None, quiet: bool
) -> None:
    """Run automated hypothesis test comparison on a CSV dataset."""
    df = pd.read_csv(data)
    result = compare(df, target=target, group=group, paired=paired)

    if not quiet:
        result.summary()

    if report:
        report_path = Path(report)
        report_content = result.to_report()
        report_path.write_text(report_content, encoding="utf-8")
        click.echo(f"Report saved to {report_path.resolve()}")


if __name__ == "__main__":
    main()
