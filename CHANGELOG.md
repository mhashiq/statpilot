# Changelog

All notable changes to StatPilot will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

---

## [Unreleased]

---

## [1.1.0] — 2026-08-02

### Added
- Major release update to **v1.1.0**.
- Expanded PyPI UI documentation with full GitHub integration links, contribution instructions, issue reporting workflow, and developer credits for **Md Mehedi Hassan** & **AuthBrain**.

---

## [0.1.2] — 2026-08-02

### Changed
- Comprehensive update to PyPI homepage documentation, adding quick-start tutorials, decision matrix, CLI references, author credits for **Md Mehedi Hassan**, and developer attribution for **AuthBrain** (https://www.authbrain.io).

---

## [0.1.1] — 2026-08-02

### Fixed
- Updated author metadata to **Md Mehedi Hassan** and developer attribution to **AuthBrain** (https://www.authbrain.io).
- Updated repository URLs to point to https://github.com/mhashiq/statpilot.

---

## [0.1.0] — 2024-01-01

### Added
- Core decision engine (`statpilot.selector`) — automatically selects the appropriate statistical test based on number of groups, pairing, normality, and variance homogeneity.
- Assumption diagnostics:
  - Shapiro-Wilk normality test per group (`statpilot.diagnostics.normality`)
  - Levene's test for variance homogeneity (`statpilot.diagnostics.variance`)
- Parametric tests: independent t-test, Welch's t-test, paired t-test, one-way ANOVA (`statpilot.statistics.parametric`)
- Non-parametric tests: Mann-Whitney U, Wilcoxon signed-rank, Kruskal-Wallis (`statpilot.statistics.nonparametric`)
- Effect size: Cohen's d with pooled standard deviation (`statpilot.effectsize.cohens`)
- `StatPilotResult` object with `.summary()`, `.plot()`, `.to_report()` methods
- Visualization: grouped boxplot with data points, KDE distribution plot (`statpilot.visualization`)
- Markdown report generation with Jinja2 template (`statpilot.reports`)
- Data validation with informative error messages (`statpilot.preprocessing`)
- CLI: `statpilot compare` command (`statpilot.cli`)
- Built-in datasets: Iris, Penguins (`statpilot.datasets`)
- pytest test suite covering decision engine, diagnostics, statistics, and integration
- GitHub Actions CI workflow (pytest + ruff, Python 3.10/3.11/3.12)
- MkDocs documentation site with decision flowchart

### Dependencies
- pandas >= 2.0
- scipy >= 1.11
- numpy >= 1.24
- matplotlib >= 3.7
- seaborn >= 0.13
- rich >= 13.0
- click >= 8.1
- jinja2 >= 3.1
- scikit-posthocs >= 0.9

[Unreleased]: https://github.com/mhashiq/statpilot/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/mhashiq/statpilot/releases/tag/v0.1.0
