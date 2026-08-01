---
title: 'StatPilot: Automated, transparent statistical analysis for researchers'
tags:
  - Python
  - statistics
  - hypothesis testing
  - reproducibility
  - research software
authors:
  - name: Md Mehedi Hassan
    affiliation: 1
affiliations:
  - name: AuthBrain (https://www.authbrain.io)
    index: 1
date: 2024-01-01
bibliography: paper.bib
---

# Summary

StatPilot is a Python package that automates the selection and execution of
appropriate statistical tests for comparing groups in tabular data. Given a
DataFrame, a target (outcome) column, and a grouping column, StatPilot runs a
decision engine that checks statistical assumptions (normality via Shapiro-Wilk;
variance homogeneity via Levene's test) and selects the most appropriate test
from a curated decision tree covering parametric and non-parametric cases.
The result object provides a plain-language explanation of *why* a particular
test was chosen, a formatted summary table, a visualization, and a
publication-ready Markdown report — all from a single function call.

# Statement of Need

Selecting the appropriate statistical test requires a chain of decisions that
researchers make inconsistently in practice [@TODO-cite-garden-of-forking-paths].
Common errors include applying parametric tests to non-normal data, ignoring
unequal variances when using the standard t-test, and omitting effect sizes
from reported results [@TODO-cite-cumming-2014].

Existing Python libraries address parts of this problem:

| Library | Provides | Gap |
|---|---|---|
| `scipy.stats` | Core test implementations | No assumption checking or test selection |
| `statsmodels` | Broad statistical models | Manual test selection required |
| `pingouin` | Comprehensive tests with effect sizes | Still requires the user to choose which function to call |

StatPilot fills the gap between these libraries and the researcher by providing
an **automated decision layer**: the user provides data and column names; the
package handles assumption checking, test selection, effect size computation,
and plain-language reporting. All decisions are exposed in the output, preserving
transparency and reproducibility.

# Decision Engine

The decision engine (`statpilot.selector`) implements the following logic:

```
n_groups == 2:
  is_paired:
    all_normal → Paired t-test
    else → Wilcoxon signed-rank
  not paired:
    all_normal and variance_homogeneous → Independent t-test
    all_normal and not variance_homogeneous → Welch's t-test
    not all_normal → Mann-Whitney U
n_groups > 2:
  all_normal and variance_homogeneous → One-way ANOVA
  else → Kruskal-Wallis
```

Each path in the tree is independently tested with synthetic data in the
package's test suite, asserting both the *decision* (which test is selected)
and the *result* (correct statistic and p-value for reference inputs).

# Comparison to Existing Tools

TODO: Add quantitative comparison (lines of code required, number of function
calls, assumption checking included by default) against pingouin and
statsmodels for a standard two-group comparison use case.

# Acknowledgements

TODO: Acknowledge funding, supervisors, or colleagues as appropriate.

# References
