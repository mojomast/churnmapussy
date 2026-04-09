from __future__ import annotations

import math

from .models import Border, Territory


def compute_layout(
    territories: list[Territory], borders: list[Border], iterations: int = 100
) -> list[Territory]:
    if not territories:
        return territories

    n = len(territories)
    radius = 0.35
    for index, territory in enumerate(territories):
        angle = (2 * math.pi * index) / n
        territory.position = (
            0.5 + radius * math.cos(angle),
            0.5 + radius * math.sin(angle),
        )

    names = {territory.name: territory for territory in territories}
    k = 0.15
    step = 0.02

    for _ in range(iterations):
        deltas = {territory.name: [0.0, 0.0] for territory in territories}

        for i, left in enumerate(territories):
            for right in territories[i + 1 :]:
                dx = left.position[0] - right.position[0]
                dy = left.position[1] - right.position[1]
                dist = max(0.01, math.hypot(dx, dy))
                force = (k * k) / dist
                nx = dx / dist * force
                ny = dy / dist * force
                deltas[left.name][0] += nx
                deltas[left.name][1] += ny
                deltas[right.name][0] -= nx
                deltas[right.name][1] -= ny

        for border in borders:
            if border.territory_a not in names or border.territory_b not in names:
                continue
            left = names[border.territory_a]
            right = names[border.territory_b]
            dx = right.position[0] - left.position[0]
            dy = right.position[1] - left.position[1]
            dist = max(0.01, math.hypot(dx, dy))
            force = border.coupling * dist
            nx = dx / dist * force
            ny = dy / dist * force
            deltas[left.name][0] += nx
            deltas[left.name][1] += ny
            deltas[right.name][0] -= nx
            deltas[right.name][1] -= ny

        for territory in territories:
            x = territory.position[0] + deltas[territory.name][0] * step
            y = territory.position[1] + deltas[territory.name][1] * step
            territory.position = (min(0.95, max(0.05, x)), min(0.95, max(0.05, y)))

    return territories
