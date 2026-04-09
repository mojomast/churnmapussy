Build ChurnMap — a code change impact territory map tool.

## What to Build

A Python CLI tool called `churnmap` that generates territory maps of codebases from git history. Each module/directory becomes a territory on a game-style map where:
- Color = change frequency (red=hot, blue=stable, grey=dead)
- Adjacency = co-change coupling (files that change together are neighbors)
- Border conflicts = high coupling between modules
- Alliances = clusters of tightly-coupled modules

## Key Requirements

1. **Git parsing**: Parse git log for commit history with file paths. Handle merges, renames, binary files, submodules, empty commits.

2. **Co-change analysis**: Build a matrix of how often file pairs appear in the same commit. Aggregate to directory level. Normalize to 0-1 coupling scores.

3. **Community detection**: Use NetworkX Louvain to find clusters (alliances). Fall back to connected components if Louvain unavailable.

4. **Force-directed layout**: Simple Fruchterman-Reingold style. Coupled territories attract, all repel slightly. 100 iterations default.

5. **ASCII renderer**: Box-drawing territory map with ANSI colors. Red/orange/yellow/blue/grey heat scale. ⚔ for border conflicts, 💀 for dead code.

6. **SVG renderer**: Rounded rectangles for territories, colored by heat. Lines for coupling, red dashed for conflicts. Legend and title.

7. **CLI**: argparse with flags: --since, --until, --max-commits, --format (ascii/svg), --output, --depth (1-3), --show-alliances, --show-borders, --include, --exclude.

## Stack
- Python 3.9+
- Rich for terminal output
- NetworkX for graph + community detection
- Standard library for SVG generation (no external SVG library)

## File Structure
```
churnmap/
├── __init__.py
├── __main__.py
├── cli.py
├── git_parser.py
├── cochange.py
├── clustering.py
├── layout.py
├── render/
│   ├── __init__.py
│   ├── ascii.py
│   └── svg.py
├── models.py
└── config.py
```

Create a proper pyproject.toml with entry point `churnmap = "churnmap.cli:main"`.

Create a test suite in `tests/` with:
- Test git parsing with a temp git repo fixture
- Test co-change matrix construction
- Test clustering/community detection
- Test CLI invocation
- Integration test on churnmap's own git repo

After building, verify by running `churnmap .` from the project directory itself.

IMPORTANT: Read the full SPEC.md file in this directory for complete details on data models, rendering, and configuration.
