"""statpilot.effectsize — Effect size computations."""

from statpilot.effectsize.cohens import (
    EffectSizeResult,
    cohens_d,
    eta_squared_anova,
    rank_biserial_r,
)

__all__ = [
    "EffectSizeResult",
    "cohens_d",
    "eta_squared_anova",
    "rank_biserial_r",
]
