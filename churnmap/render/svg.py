from __future__ import annotations

from html import escape

from ..models import TerritoryMap


def _color(heat: float) -> str:
    if heat > 0.75:
        return "#e53935"
    if heat > 0.5:
        return "#fb8c00"
    if heat > 0.25:
        return "#fdd835"
    if heat > 0.05:
        return "#1e88e5"
    return "#9e9e9e"


def render_svg(map_data: TerritoryMap) -> str:
    width, height = 1000, 700
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        '<rect width="100%" height="100%" fill="#111827"/>',
        f'<text x="24" y="36" fill="white" font-size="24" font-family="sans-serif">ChurnMap - {escape(map_data.repo_path)} ({map_data.total_commits} commits)</text>',
        '<text x="24" y="60" fill="#cbd5e1" font-size="12" font-family="sans-serif">Legend: red=hot, orange=warm, yellow=active, blue=stable, grey=dead</text>',
    ]
    for alliance in map_data.alliances:
        members = [t for t in map_data.territories if t.name in alliance.territories]
        if not members:
            continue
        min_x = min(t.position[0] for t in members) * (width - 180) + 30
        min_y = min(t.position[1] for t in members) * (height - 180) + 70
        max_x = max(t.position[0] for t in members) * (width - 180) + 200
        max_y = max(t.position[1] for t in members) * (height - 180) + 140
        parts.append(
            f'<rect x="{min_x:.1f}" y="{min_y:.1f}" width="{max_x - min_x:.1f}" height="{max_y - min_y:.1f}" fill="none" stroke="#94a3b8" stroke-dasharray="8,5" opacity="0.8"/>'
        )
    for border in map_data.borders:
        left = next(
            (t for t in map_data.territories if t.name == border.territory_a), None
        )
        right = next(
            (t for t in map_data.territories if t.name == border.territory_b), None
        )
        if not left or not right:
            continue
        x1, y1 = (
            left.position[0] * (width - 120) + 60,
            left.position[1] * (height - 140) + 90,
        )
        x2, y2 = (
            right.position[0] * (width - 120) + 60,
            right.position[1] * (height - 140) + 90,
        )
        style = (
            'stroke="#ef4444" stroke-width="3" stroke-dasharray="6,4"'
            if border.conflict
            else f'stroke="#64748b" stroke-width="{max(1.2, border.coupling * 5):.1f}"'
        )
        parts.append(
            f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" {style} />'
        )
    for territory in map_data.territories:
        x = territory.position[0] * (width - 180) + 40
        y = territory.position[1] * (height - 180) + 70
        size = 50 + min(70, territory.change_count * 8)
        fill = _color(territory.heat)
        parts.append(
            f'<rect x="{x:.1f}" y="{y:.1f}" width="{size:.1f}" height="{size * 0.6:.1f}" rx="14" ry="14" fill="{fill}" fill-opacity="0.9" stroke="#e5e7eb"/>'
        )
        parts.append(
            f'<text x="{x + 12:.1f}" y="{y + 28:.1f}" fill="#0f172a" font-size="16" font-family="sans-serif">{escape(territory.name)}</text>'
        )
        parts.append(
            f'<text x="{x + 12:.1f}" y="{y + 50:.1f}" fill="#0f172a" font-size="12" font-family="sans-serif">{territory.change_count} commits</text>'
        )
        if territory.alliance_id is not None:
            parts.append(
                f'<text x="{x + 12:.1f}" y="{y + 66:.1f}" fill="#0f172a" font-size="11" font-family="sans-serif">Alliance {territory.alliance_id}</text>'
            )
    parts.append("</svg>")
    return "\n".join(parts)
