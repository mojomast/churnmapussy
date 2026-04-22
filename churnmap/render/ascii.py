from __future__ import annotations

import io
import math

from rich.console import Console
from rich.text import Text

from ..models import TerritoryMap


def _heat_symbol(heat: float) -> tuple[str, str]:
    if heat > 0.75:
        return "🔴", "red"
    if heat > 0.5:
        return "🟠", "dark_orange"
    if heat > 0.25:
        return "🟡", "yellow"
    if heat > 0.05:
        return "🔵", "blue"
    return "⚪", "grey70"


def _legend_lines() -> list[str]:
    return [
        "Legend: 🔴 hot  🟠 warm  🟡 active  🔵 stable  ⚪ dead",
        "Borders: ⚔ conflict  ⚡ strong  · weak",
    ]


def _build_grid(
    map_data: TerritoryMap, show_alliances: bool, show_borders: bool
) -> list[str]:
    territories = sorted(map_data.territories, key=lambda item: item.name)
    if not territories:
        return ["No territories found"]

    cols = max(1, math.ceil(math.sqrt(len(territories))))
    rows = math.ceil(len(territories) / cols)
    box_width = 22
    lines: list[str] = []

    def cell_line(text: str = "", fill: str = " ") -> str:
        return text.ljust(box_width - 2, fill)

    for row in range(rows):
        chunk = territories[row * cols : (row + 1) * cols]
        top = "".join(f"┌{cell_line('')}┐  " for _ in chunk).rstrip()
        body1 = []
        body2 = []
        body3 = []
        body4 = []
        bottom = []
        for territory in chunk:
            icon, _ = _heat_symbol(territory.heat)
            alliance = (
                f"A{territory.alliance_id}"
                if show_alliances and territory.alliance_id is not None
                else ""
            )
            border_bits = []
            if show_borders:
                related = [
                    border
                    for border in map_data.borders
                    if border.territory_a == territory.name
                    or border.territory_b == territory.name
                ]
                if related:
                    if any(border.conflict for border in related):
                        border_bits.append("⚔")
                    elif any(border.coupling >= 0.3 for border in related):
                        border_bits.append("⚡")
                    else:
                        border_bits.append("·")
            body1.append(f"│ {icon} {cell_line(territory.name)} │  ")
            body2.append(f"│ {cell_line(f'({territory.change_count} commits)')} │  ")
            body3.append(
                f"│ {cell_line((alliance + ' ' + ' '.join(border_bits)).strip())} │  "
            )
            body4.append(f"│ {cell_line('heat ' + f'{territory.heat:.2f}')} │  ")
            bottom.append(f"└{cell_line('')}┘  ")
        lines.extend(
            [
                top.rstrip(),
                "".join(body1).rstrip(),
                "".join(body2).rstrip(),
                "".join(body3).rstrip(),
                "".join(body4).rstrip(),
                "".join(bottom).rstrip(),
            ]
        )
    return lines


def render_ascii(
    map_data: TerritoryMap, show_alliances: bool = False, show_borders: bool = False
) -> str:
    buffer = io.StringIO()
    console = Console(width=120, file=buffer, force_terminal=False, color_system=None)
    console.print("ChurnMap")
    for line in _legend_lines():
        console.print(line)

    for line in _build_grid(map_data, show_alliances, show_borders):
        console.print(line)

    if show_alliances and map_data.alliances:
        console.print("Alliances")
        for alliance in map_data.alliances:
            console.print(f"{alliance.name}: {', '.join(alliance.territories)}")

    if show_borders and map_data.borders:
        console.print("Borders")
        for border in map_data.borders:
            marker = "⚔" if border.conflict else "·"
            console.print(
                f"{marker} {border.territory_a} <-> {border.territory_b} ({border.coupling:.2f})"
            )

    return buffer.getvalue()
