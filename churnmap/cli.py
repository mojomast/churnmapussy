from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .cochange import build_territory_map
from .config import DEFAULT_CONFIG
from .git_parser import parse_git_log
from .layout import compute_layout
from .render import render_ascii, render_svg
from . import __version__


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="churnmap")
    parser.add_argument("repo", nargs="?", default=".")
    parser.add_argument("--version", action="version", version=__version__)
    parser.add_argument("--since")
    parser.add_argument("--until")
    parser.add_argument(
        "--max-commits", type=int, default=DEFAULT_CONFIG["max_commits"]
    )
    parser.add_argument(
        "--format", choices=["ascii", "svg"], default=DEFAULT_CONFIG["format"]
    )
    parser.add_argument("--output")
    parser.add_argument(
        "--depth", type=int, choices=[1, 2, 3], default=DEFAULT_CONFIG["depth"]
    )
    parser.add_argument("--show-alliances", action="store_true")
    parser.add_argument("--show-borders", action="store_true")
    parser.add_argument("--include", action="append")
    parser.add_argument("--exclude", action="append")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    exclude_patterns = list(DEFAULT_CONFIG["exclude"])
    if args.exclude:
        exclude_patterns.extend(args.exclude)

    try:
        commits = parse_git_log(
            args.repo,
            since=args.since,
            until=args.until,
            max_commits=args.max_commits,
            skip_merge_commits=DEFAULT_CONFIG["skip_merge_commits"],
            include=args.include,
            exclude=exclude_patterns,
        )
    except Exception as exc:
        print(
            f"churnmap: failed to read git history for {args.repo}: {exc}",
            file=sys.stderr,
        )
        return 1
    territory_map = build_territory_map(
        commits,
        repo_path=args.repo,
        depth=args.depth,
        coupling_threshold=DEFAULT_CONFIG["coupling_threshold"],
        conflict_threshold=DEFAULT_CONFIG["conflict_threshold"],
    )
    compute_layout(
        territory_map.territories,
        territory_map.borders,
        iterations=DEFAULT_CONFIG["layout_iterations"],
    )

    if args.format == "svg":
        output = render_svg(territory_map)
    else:
        output = render_ascii(
            territory_map,
            show_alliances=args.show_alliances,
            show_borders=args.show_borders,
        )

    if args.output:
        Path(args.output).write_text(output, encoding="utf-8")
    else:
        sys.stdout.write(output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
