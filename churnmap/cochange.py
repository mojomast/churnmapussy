from __future__ import annotations

from collections import Counter, defaultdict
from itertools import combinations

from .models import Border, Commit, Territory, TerritoryMap


def _territory_name(path: str, depth: int) -> str:
    parts = [part for part in path.split("/") if part]
    if not parts:
        return path
    return "/".join(parts[: max(1, depth)])


def build_cochange_matrix(
    commits: list[Commit], depth: int = 2
) -> dict[tuple[str, str], int]:
    matrix: Counter[tuple[str, str]] = Counter()
    for commit in commits:
        territories = {_territory_name(path, depth) for path in commit.files}
        for left, right in combinations(sorted(territories), 2):
            matrix[(left, right)] += 1
    return dict(matrix)


def _change_counts(commits: list[Commit], depth: int) -> dict[str, int]:
    counts: Counter[str] = Counter()
    files_by_territory: defaultdict[str, set[str]] = defaultdict(set)
    for commit in commits:
        for path in commit.files:
            territory = _territory_name(path, depth)
            counts[territory] += 1
            files_by_territory[territory].add(path)
    return counts, files_by_territory


def detect_coupling(
    matrix: dict[tuple[str, str], int], threshold: float = 0.3, total_commits: int = 1
) -> list[Border]:
    borders: list[Border] = []
    for (left, right), count in sorted(matrix.items()):
        coupling = min(1.0, count / max(1, total_commits))
        if coupling >= threshold:
            borders.append(Border(left, right, coupling, coupling >= threshold))
    return borders


def build_territory_map(
    commits: list[Commit],
    repo_path: str,
    depth: int = 2,
    coupling_threshold: float = 0.3,
    conflict_threshold: float = 0.6,
) -> TerritoryMap:
    matrix = build_cochange_matrix(commits, depth=depth)
    change_counts, files_by_territory = _change_counts(commits, depth)
    total_commits = len(commits)
    max_changes = max(change_counts.values(), default=1)

    territories = [
        Territory(
            name=name,
            path=name,
            change_count=count,
            heat=count / max_changes,
            position=(0.0, 0.0),
            alliance_id=None,
            files=sorted(files_by_territory[name]),
        )
        for name, count in sorted(change_counts.items())
    ]

    borders: list[Border] = []
    for (left, right), count in sorted(matrix.items()):
        coupling = count / max(1, total_commits)
        if coupling >= coupling_threshold:
            borders.append(
                Border(left, right, coupling, coupling >= conflict_threshold)
            )

    from .clustering import detect_communities

    alliances = detect_communities(matrix)
    return TerritoryMap(
        territories=territories,
        borders=borders,
        alliances=alliances,
        total_commits=total_commits,
        repo_path=repo_path,
        depth=depth,
    )
