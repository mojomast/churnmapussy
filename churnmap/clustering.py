from __future__ import annotations

from collections import defaultdict

try:
    import networkx as nx
except ModuleNotFoundError:  # pragma: no cover
    nx = None

from .models import Alliance


def _common_prefix(paths: list[list[str]]) -> list[str]:
    if not paths:
        return []
    prefix = paths[0]
    for parts in paths[1:]:
        next_prefix: list[str] = []
        for left, right in zip(prefix, parts):
            if left != right:
                break
            next_prefix.append(left)
        prefix = next_prefix
        if not prefix:
            break
    return prefix


def _alliance_name(territories: list[str]) -> str:
    if not territories:
        return "Alliance"
    prefix = _common_prefix([territory.split("/") for territory in territories])
    if prefix:
        return "/".join(prefix)
    return " + ".join(territories[:3])


def detect_communities(matrix: dict[tuple[str, str], int]) -> list[Alliance]:
    if nx is None:
        communities = _connected_components(matrix)
        weight_lookup = matrix
    else:
        graph = nx.Graph()
        for (left, right), weight in matrix.items():
            graph.add_edge(left, right, weight=weight)

        if graph.number_of_nodes() == 0:
            return []

        communities = None
        if hasattr(nx.community, "louvain_communities"):
            try:
                communities = nx.community.louvain_communities(graph, weight="weight")
            except Exception:
                communities = None
        if communities is None:
            communities = list(nx.connected_components(graph))
        weight_lookup = {
            tuple(sorted((left, right))): weight
            for (left, right), weight in matrix.items()
        }

    alliances: list[Alliance] = []
    for index, community in enumerate(communities):
        territories = sorted(community)
        internal_weights = []
        for left in territories:
            for right in territories:
                if left >= right:
                    continue
                internal_weights.append(weight_lookup.get((left, right), 0))
        cohesion = sum(internal_weights) / max(1, len(internal_weights))
        alliances.append(
            Alliance(index, _alliance_name(territories), territories, cohesion)
        )
    return alliances


def _connected_components(matrix: dict[tuple[str, str], int]) -> list[set[str]]:
    adjacency: dict[str, set[str]] = defaultdict(set)
    for (left, right), _ in matrix.items():
        adjacency[left].add(right)
        adjacency[right].add(left)

    seen: set[str] = set()
    components: list[set[str]] = []
    for node in adjacency:
        if node in seen:
            continue
        stack = [node]
        component: set[str] = set()
        while stack:
            current = stack.pop()
            if current in seen:
                continue
            seen.add(current)
            component.add(current)
            stack.extend(adjacency[current] - seen)
        components.append(component)
    return components
