from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class Commit:
    hash: str
    date: str
    message: str
    files: list[str]


@dataclass
class Territory:
    name: str
    path: str
    change_count: int
    heat: float
    position: tuple[float, float]
    alliance_id: int | None = None
    files: list[str] = field(default_factory=list)


@dataclass
class Border:
    territory_a: str
    territory_b: str
    coupling: float
    conflict: bool


@dataclass
class Alliance:
    id: int
    name: str
    territories: list[str]
    cohesion: float


@dataclass
class TerritoryMap:
    territories: list[Territory]
    borders: list[Border]
    alliances: list[Alliance]
    total_commits: int
    repo_path: str
    depth: int
