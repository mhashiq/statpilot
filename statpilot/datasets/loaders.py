"""
Sample dataset loaders for testing and quickstarts.
"""

from __future__ import annotations

import pandas as pd
import seaborn as sns


def load_iris() -> pd.DataFrame:
    """Load classic Fisher's Iris dataset."""
    return sns.load_dataset("iris")


def load_penguins() -> pd.DataFrame:
    """Load Palmer Penguins dataset."""
    return sns.load_dataset("penguins").dropna()
