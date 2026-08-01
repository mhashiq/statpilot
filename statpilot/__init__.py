"""
StatPilot — Automated, transparent statistical analysis for researchers.

Public API
----------
compare : Run the full automated analysis pipeline.
validate : Validate a DataFrame for StatPilot compatibility.
StatPilotResult : Result object returned by compare().

Examples
--------
>>> import pandas as pd
>>> from statpilot import compare
>>> df = pd.read_csv("my_data.csv")
>>> result = compare(df, target="score", group="treatment")
>>> result.summary()
>>> result.to_report()
"""

from statpilot._compare import compare
from statpilot._result import StatPilotResult
from statpilot.preprocessing.validate import validate

__version__ = "0.1.2"
__author__ = "Md Mehedi Hassan (AuthBrain)"
__license__ = "MIT"

__all__ = [
    "compare",
    "validate",
    "StatPilotResult",
    "__version__",
]
