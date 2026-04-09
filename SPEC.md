# ChurnMap — Code Change Impact Territory Map

## Overview

ChurnMap generates a **territory map** (think: Risk/Civilization game map) of your codebase where:
- Each module/directory is a **territory**
- Territories that frequently change together are **adjacent** (co-change analysis)
- Territory **color** = change frequency (hot = red, stable = blue, dead = grey)
- **Border conflicts** = high coupling between adjacent territories
- **Unclaimed territory** = orphaned/dead code with no recent changes
- **Alliances** = clusters of files that always change as a unit

Uses a **game-map metaphor** for code sociology. Not a dependency graph — it's a *behavioral* map based on git history co-change analysis.

## Architecture

```
churnmap/
├── __init__.py
├── __main__.py         # CLI entry point
├── cli.py              # argparse CLI with subcommands
├── git_parser.py       # Parse git log for commit history
├── cochange.py         # Build co-change matrix from commits
├── clustering.py       # Community detection (Louvain) + territory assignment
├── layout.py           # Force-directed layout using co-change as attraction
├── render/
│   ├── __init__.py
│   ├── ascii.py        # ASCII territory map renderer
│   └── svg.py          # SVG territory map renderer
├── models.py           # Data classes: Territory, Border, Alliance, Map
└── config.py           # Default configuration values
```

## CLI Surface

```bash
# Generate territory map for current repo
churnmap .

# Specify commit range
churnmap . --since="6 months ago" --until="today"

# Limit commits analyzed
churnmap . --max-commits=500

# Output format
churnmap . --format=ascii    # default
churnmap . --format=svg      # SVG output
churnmap . --output=map.svg  # write to file

# Granularity
churnmap . --depth=1         # top-level dirs only
churnmap . --depth=2         # 2 levels deep (default)
churnmap . --depth=3         # 3 levels deep

# Show alliances (clusters)
churnmap . --show-alliances

# Show border conflicts
churnmap . --show-borders

# Filter
churnmap . --include="src/**" --exclude="vendor/**"

# Full help
churnmap --help
```

## Data Flow

```
git log → commit list → file-path-per-commit list
  ↓
co-change matrix (file pair → co-commit count)
  ↓
aggregate to module/directory level
  ↓
community detection (Louvain) → alliance clusters
  ↓
force-directed layout → territory positions
  ↓
render: ASCII (terminal) or SVG
```

## Core Data Models

```python
@dataclass
class Territory:
    name: str               # module/directory path
    path: str               # full path
    change_count: int       # total commits touching this module
    heat: float             # 0.0-1.0 normalized change frequency
    position: tuple[float, float]  # x, y from layout
    alliance_id: int        # Louvain cluster ID
    files: list[str]        # files in this territory

@dataclass
class Border:
    territory_a: str        # territory name
    territory_b: str        # territory name
    coupling: float         # 0.0-1.0 co-change strength
    conflict: bool          # True if coupling > threshold

@dataclass
class Alliance:
    id: int
    name: str               # auto-generated from member names
    territories: list[str]  # territory names
    cohesion: float         # avg intra-cluster coupling

@dataclass
class TerritoryMap:
    territories: list[Territory]
    borders: list[Border]
    alliances: list[Alliance]
    total_commits: int
    repo_path: str
    depth: int
```

## Rendering Details

### ASCII Renderer

The ASCII renderer creates a terminal-friendly territory map using box-drawing characters and ANSI colors:

```
┌─────────────────────────────────────────────────┐
│  🔴 auth/        ┃  🟡 api/          ┃  🔵 utils/ │
│  (42 commits)    ┃  (28 commits)     ┃  (3 commits) │
│  ⚔ HIGH coupling ┃  ⚔ MED coupling   ┃  Dead code   │
│  Alliance: Core  ┃  Alliance: Core   ┃              │
├──────────────────╂───────────────────╂──────────────┤
│  🟠 models/      ┃  ⚪ static/                     │
│  (19 commits)    ┃  (0 commits)                    │
│                  ┃  💀 Orphaned                     │
└─────────────────────────────────────────────────┘
```

Color mapping:
- 🔴 Red: heat > 0.75 (very high change frequency)
- 🟠 Orange: heat 0.5-0.75
- 🟡 Yellow: heat 0.25-0.5
- 🔵 Blue: heat 0.05-0.25 (stable)
- ⚪ Grey: heat < 0.05 (dead/orphaned code)

Border indicators:
- ⚔ `HIGH` = coupling > 0.6 (border conflict)
- ⚡ `MED` = coupling 0.3-0.6
- · `LOW` = coupling < 0.3

Alliance labels shown when `--show-alliances` flag is used.

### SVG Renderer

Generates an SVG with:
- Rectangles/rounded-rects for territories, colored by heat
- Lines between territories, thickness = coupling strength
- Red dashed lines for border conflicts
- Grouped clusters for alliances
- Legend showing color scale and symbols
- Title with repo name and commit count

## Git Parsing

```python
def parse_git_log(repo_path: str, since: str = None, until: str = None, 
                  max_commits: int = None) -> list[Commit]:
    """Parse git log into structured commits.
    
    Uses: git log --pretty=format:'%H|%ai|%s' --name-only
    Returns list of Commit(hash, date, message, files)
    """
```

Must handle:
- Merge commits (skip or include, configurable)
- Renamed files (git log --diff-filter=R --summary)
- Binary files (skip)
- Submodules (skip)
- Empty commits (skip)

## Co-Change Analysis

```python
def build_cochange_matrix(commits: list[Commit], depth: int = 2) -> CochangeMatrix:
    """Build co-change matrix from commits.
    
    For each pair of files appearing in the same commit, increment count.
    Aggregate to directory level based on depth.
    Normalize by total commits to get coupling score 0-1.
    """

def detect_coupling(matrix: CochangeMatrix, threshold: float = 0.3) -> list[Border]:
    """Find borders with coupling above threshold."""
```

## Clustering

```python
def detect_communities(matrix: CochangeMatrix) -> list[Alliance]:
    """Use Louvain community detection on co-change graph.
    
    NetworkX implementation: community.louvain_communities()
    """
```

If NetworkX Louvain isn't available, fall back to connected components.

## Force-Directed Layout

```python
def compute_layout(territories: list[Territory], borders: list[Border],
                   iterations: int = 100) -> list[Territory]:
    """Force-directed layout.
    
    - Coupled territories attract (force proportional to coupling)
    - All territories repel each other slightly (avoid overlap)
    - Converge over iterations
    """
```

Simple Fruchterman-Reingold style, no external layout library needed.

## Configuration Defaults

```python
DEFAULT_CONFIG = {
    "depth": 2,
    "max_commits": 1000,
    "coupling_threshold": 0.3,
    "conflict_threshold": 0.6,
    "dead_threshold": 0.05,
    "layout_iterations": 100,
    "format": "ascii",
    "include": None,
    "exclude": None,
    "skip_merge_commits": True,
}
```

## Dependencies

```toml
[project]
name = "churnmap"
version = "0.1.0"
requires-python = ">=3.9"
dependencies = [
    "rich>=13.0",
    "networkx>=3.0",
]

[project.optional-dependencies]
dev = [
    "pytest>=7.0",
    "pytest-cov",
]

[project.scripts]
churnmap = "churnmap.cli:main"
```

## Success Criteria

- [ ] `churnmap .` generates territory map from current git repo
- [ ] Co-change analysis correctly identifies coupled modules
- [ ] ASCII rendering produces readable territory visualization
- [ ] Dead code (grey territories) correctly identified
- [ ] Works on any git repo with 50+ commits
- [ ] SVG output produces valid, viewable SVG
- [ ] CLI flags all work as documented
- [ ] Alliance/cluster detection produces meaningful groupings

## Testing Strategy

1. Unit tests for git parsing (use a temp git repo fixture)
2. Unit tests for co-change matrix construction
3. Unit tests for clustering
4. Integration test: run on a real git repo (can use churnmap's own repo)
5. Visual validation: inspect ASCII and SVG output manually

## Naming Conventions

- Module names: snake_case
- Class names: PascalCase
- CLI flags: kebab-case (`--show-alliances`)
- Variables: snake_case
- Constants: UPPER_SNAKE_CASE
