from __future__ import annotations

from collections import Counter, defaultdict
from itertools import combinations

from .models import Border, Commit, Territory, TerritoryMap


def _territory_name(path: str, depth: int) -> str:
    parts = [part for part in path.split("/") if part]
    if not parts:
        return "_root"
    if len(parts) == 1:
        return "_root"
    directory_parts = parts[:-1]
    return "/".join(directory_parts[: max(1, depth - 1)]) or "_root"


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
    matrix: dict[tuple[str, str], int],
    threshold: float = 0.3,
    conflict_threshold: float = 0.6,
    total_commits: int = 1,
) -> list[Border]:
    borders: list[Border] = []
    for (left, right), count in sorted(matrix.items()):
        coupling = min(1.0, count / max(1, total_commits))
        if coupling >= threshold:
            borders.append(
                Border(left, right, coupling, coupling >= conflict_threshold)
            )
    return borders


def _common_prefix(parts_a: list[str], parts_b: list[str]) -> list[str]:
    prefix: list[str] = []
    for left, right in zip(parts_a, parts_b):
        if left != right:
            break
        prefix.append(left)
    return prefix


def _alliance_name(territories: list[str]) -> str:
    if not territories:
        return "Alliance"
    split_paths = [territory.split("/") for territory in territories]
    prefix = split_paths[0]
    for parts in split_paths[1:]:
        prefix = _common_prefix(prefix, parts)
        if not prefix:
            break
    if prefix:
        return "/".join(prefix)
    return " + ".join(territories[:3])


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
            heat=min(1.0, count / max_changes),
            position=(0.0, 0.0),
            alliance_id=None,
            files=sorted(files_by_territory[name]),
        )
        for name, count in sorted(change_counts.items())
    ]

    borders = detect_coupling(
        matrix,
        threshold=coupling_threshold,
        conflict_threshold=conflict_threshold,
        total_commits=total_commits,
    )

    from .clustering import detect_communities

    alliances = detect_communities(matrix)
    alliance_lookup: dict[str, int] = {}
    for alliance in alliances:
        alliance.name = _alliance_name(alliance.territories)
        for territory_name in alliance.territories:
            alliance_lookup[territory_name] = alliance.id

    for territory in territories:
        territory.alliance_id = alliance_lookup.get(territory.name)

    return TerritoryMap(
        territories=territories,
        borders=borders,
        alliances=alliances,
        total_commits=total_commits,
        repo_path=repo_path,
        depth=depth,
    )
