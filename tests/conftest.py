"""
Pytest configuration and shared fixtures.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
import pytest


@pytest.fixture
def rng():
    """Deterministic random generator."""
    return np.random.default_rng(42)


@pytest.fixture
def normal_two_groups(rng):
    """Two independent normal groups with equal variance."""
    g1 = rng.normal(loc=10.0, scale=2.0, size=30).tolist()
    g2 = rng.normal(loc=12.0, scale=2.0, size=30).tolist()
    return {"GroupA": g1, "GroupB": g2}


@pytest.fixture
def normal_unequal_variance_two_groups(rng):
    """Two independent normal groups with unequal variance."""
    g1 = rng.normal(loc=10.0, scale=1.0, size=30).tolist()
    g2 = rng.normal(loc=12.0, scale=5.0, size=30).tolist()
    return {"GroupA": g1, "GroupB": g2}


@pytest.fixture
def nonnormal_two_groups(rng):
    """Two independent non-normal (exponential) groups."""
    g1 = rng.exponential(scale=1.0, size=30).tolist()
    g2 = rng.exponential(scale=2.0, size=30).tolist()
    return {"GroupA": g1, "GroupB": g2}


@pytest.fixture
def normal_three_groups(rng):
    """Three independent normal groups with equal variance."""
    g1 = rng.normal(loc=10.0, scale=2.0, size=25).tolist()
    g2 = rng.normal(loc=12.0, scale=2.0, size=25).tolist()
    g3 = rng.normal(loc=15.0, scale=2.0, size=25).tolist()
    return {"GroupA": g1, "GroupB": g2, "GroupC": g3}


@pytest.fixture
def sample_df(normal_two_groups):
    """Pandas DataFrame representation of normal_two_groups."""
    rows = []
    for g, vals in normal_two_groups.items():
        for v in vals:
            rows.append({"score": v, "treatment": g})
    return pd.DataFrame(rows)
