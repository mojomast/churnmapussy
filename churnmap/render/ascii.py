from __future__ import annotations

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


def render_ascii(
    map_data: TerritoryMap, show_alliances: bool = False, show_borders: bool = False
) -> str:
    console = Console(width=100, record=True, color_system="standard")
    console.print("[bold]ChurnMap[/bold]")
    for territory in sorted(map_data.territories, key=lambda item: item.name):
        icon, color = _heat_symbol(territory.heat)
        text = Text()
        text.append(f"{icon} {territory.name} ", style=color)
        text.append(f"({territory.change_count} commits)")
        if territory.heat <= 0.05:
            text.append("  💀 Orphaned", style="grey70")
        console.print(text)

    if show_alliances and map_data.alliances:
        console.print("[bold]Alliances[/bold]")
        for alliance in map_data.alliances:
            console.print(f"{alliance.name}: {', '.join(alliance.territories)}")

    if show_borders and map_data.borders:
        console.print("[bold]Borders[/bold]")
        for border in map_data.borders:
            marker = "⚔" if border.conflict else "·"
            console.print(
                f"{marker} {border.territory_a} <-> {border.territory_b} ({border.coupling:.2f})"
            )

    return console.export_text()
