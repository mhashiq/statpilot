# Contributing to StatPilot

Thank you for considering a contribution to StatPilot! This guide covers everything you need to get started.

---

## Code of Conduct

Please be respectful and constructive in all interactions. We follow the [Contributor Covenant](https://www.contributor-covenant.org/).

---

## Getting Started

### 1. Fork and clone

```bash
git clone https://github.com/mhashiq/statpilot.git
cd statpilot
```

### 2. Set up the development environment

We recommend using a virtual environment:

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -e ".[dev]"
```

### 3. Verify the setup

```bash
pytest          # all tests should pass
ruff check .    # no lint errors
```

---

## Development Workflow

### Running tests

```bash
# Run the full test suite
pytest

# Run with coverage
pytest --cov=statpilot --cov-report=term-missing

# Run a specific test file
pytest tests/test_selector.py -v

# Run a specific test
pytest tests/test_selector.py::test_two_groups_normal_equal_variance -v
```

### Linting and formatting

```bash
# Check for issues
ruff check .

# Auto-fix what can be fixed
ruff check . --fix

# Format code
ruff format .
```

### Building docs locally

```bash
mkdocs serve
# Open http://127.0.0.1:8000 in your browser
```

---

## What to Contribute

### Priority areas

The most valuable contributions are in priority order:

1. **Decision engine correctness** — if you find a case where StatPilot selects the wrong test, open an issue with a minimal reproducible example. This is the most important correctness surface.
2. **Test coverage** — the `selector/` and `statistics/` modules are the top priority. See `tests/test_selector.py` for examples of the style we want.
3. **Non-parametric post-hoc tests** — Dunn's test for Kruskal-Wallis (scheduled v0.2, early contributions welcome).
4. **Additional effect sizes** — eta-squared for ANOVA, rank-biserial r for Mann-Whitney.
5. **Export formats** — CSV, Excel, LaTeX (scheduled v0.3).

### Good first issues

Look for issues labelled [`good-first-issue`](https://github.com/mhashiq/statpilot/labels/good-first-issue) on GitHub.

---

## Writing Decision Engine Tests

Tests for `selector/` should assert **which test gets chosen** for a known synthetic scenario, not just that the code runs without error:

```python
def test_two_groups_nonnormal(nonnormal_two_groups):
    """Non-normal data → Mann-Whitney U."""
    config = select_test(
        n_groups=2,
        is_paired=False,
        all_normal=False,
        variance_homogeneous=True,
    )
    assert config.name == "Mann-Whitney U"
```

Do not write tests that only assert `result is not None`.

---

## Docstring Style

Use NumPy-style docstrings throughout. This is what `mkdocstrings` picks up for the API reference:

```python
def my_function(x: float, y: float) -> float:
    """
    Compute something useful.

    Parameters
    ----------
    x : float
        Description of x.
    y : float
        Description of y.

    Returns
    -------
    float
        Description of the return value.

    Examples
    --------
    >>> my_function(1.0, 2.0)
    3.0
    """
```

---

## Submitting a Pull Request

1. Create a branch from `main`: `git checkout -b feat/my-feature`
2. Make your changes, add tests for new functionality.
3. Ensure `pytest` and `ruff check .` both pass.
4. Push and open a PR against `main`.
5. Fill in the PR template — describe what changed and why.

We aim to review PRs within one week.

---

## Release Process (maintainers only)

1. Update `CHANGELOG.md` under `[Unreleased]`.
2. Bump version in `pyproject.toml`.
3. Commit: `git commit -m "chore: release v0.x.0"`
4. Tag: `git tag v0.x.0 && git push --tags`
5. GitHub Actions will build the distribution.
6. Upload to TestPyPI, verify, then upload to PyPI.
7. Create a GitHub Release — the Zenodo integration auto-mints a DOI.
