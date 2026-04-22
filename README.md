# ChurnMap — Code Territory Map

ChurnMap visualizes git repository churn as territorial maps. It parses git history to identify files that change together (alliances) and files that change in isolation (borders), then renders the result as an ASCII or SVG map.

## Overview

Understanding code ownership and coupling is hard in large codebases. ChurnMap makes it visual by treating the repository as a territory:

- **Territories**: Files grouped by how often they change together
- **Alliances**: Files with high co-change probability (they move as a bloc)
- **Borders**: Boundaries between territories with low coupling
- **Depth levels**: 1 (module), 2 (package), or 3 (file-level) granularity

## Installation

```bash
pip install .
```

## Usage

```bash
# Generate ASCII map of current directory
churnmap

# SVG output with alliances shown
churnmap --format svg --show-alliances --output map.svg

# Filter by date range
churnmap --since 2024-01-01 --until 2024-06-01

# Include/exclude patterns
churnmap --include "*.py" --exclude "tests/*"
```

## Architecture

- `git_parser.py` — Parses git log into change events
- `cochange.py` — Builds co-change matrix and territory map
- `clustering.py` — Hierarchical clustering of files into territories
- `layout.py` — Computes spatial layout for rendering
- `render/` — ASCII and SVG renderers
- `config.py` — Default configuration

## Development

```bash
python -m pytest tests/ -q
```

## License

MIT
