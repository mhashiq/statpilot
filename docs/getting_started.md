# Getting Started

## Installation

Install StatPilot from PyPI:

```bash
pip install statpilot
```

## Quick Example

```python
import pandas as pd
from statpilot import compare

df = pd.read_csv("data.csv")
result = compare(df, target="measurement", group="condition")

# View summary table
result.summary()

# Generate report
print(result.to_report())
```
