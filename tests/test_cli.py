"""
Unit and integration tests for StatPilot CLI commands.
"""

import pandas as pd
import pytest
from click.testing import CliRunner

from statpilot.cli import main


@pytest.fixture
def cli_csv_path(tmp_path):
    csv_file = tmp_path / "test_data.csv"
    df = pd.DataFrame(
        {
            "score": [10.1, 11.2, 12.3, 14.5, 15.6, 16.7],
            "treatment": ["control", "control", "control", "drug", "drug", "drug"],
        }
    )
    df.to_csv(csv_file, index=False)
    return str(csv_file)


def test_cli_compare_basic(cli_csv_path):
    runner = CliRunner()
    result = runner.invoke(main, ["compare", "-d", cli_csv_path, "-t", "score", "-g", "treatment"])
    assert result.exit_code == 0
    assert "StatPilot Analysis" in result.output


def test_cli_compare_quiet_and_report(cli_csv_path, tmp_path):
    report_file = tmp_path / "output_report.md"
    runner = CliRunner()
    result = runner.invoke(
        main,
        [
            "compare",
            "-d",
            cli_csv_path,
            "-t",
            "score",
            "-g",
            "treatment",
            "--quiet",
            "-r",
            str(report_file),
        ],
    )
    assert result.exit_code == 0
    assert "StatPilot Analysis" not in result.output
    assert report_file.exists()
    assert "Report saved to" in result.output
    content = report_file.read_text(encoding="utf-8")
    assert "# StatPilot Analysis Report" in content


def test_cli_compare_paired(tmp_path):
    csv_file = tmp_path / "paired_data.csv"
    df = pd.DataFrame(
        {
            "score": [10.0, 12.0, 14.0, 11.0, 15.0, 18.0],
            "time": ["pre", "pre", "pre", "post", "post", "post"],
        }
    )
    df.to_csv(csv_file, index=False)

    runner = CliRunner()
    result = runner.invoke(
        main, ["compare", "-d", str(csv_file), "-t", "score", "-g", "time", "--paired"]
    )
    assert result.exit_code == 0
    assert "Paired" in result.output
