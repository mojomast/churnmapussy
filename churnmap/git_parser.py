from __future__ import annotations

import fnmatch
import re
import subprocess
from pathlib import Path

from .config import DEFAULT_CONFIG
from .models import Commit

BINARY_EXTENSIONS = {
    ".png",
    ".jpg",
    ".jpeg",
    ".gif",
    ".bmp",
    ".ico",
    ".pdf",
    ".zip",
    ".gz",
    ".bz2",
    ".xz",
    ".so",
    ".dll",
    ".exe",
    ".bin",
    ".class",
}


def _git(repo_path: str, args: list[str]) -> str:
    result = subprocess.run(
        ["git", "-C", repo_path, *args],
        check=True,
        capture_output=True,
        text=True,
    )
    return result.stdout


def _normalize_patterns(patterns: str | list[str] | None) -> list[str]:
    if patterns is None:
        return []
    if isinstance(patterns, str):
        return [patterns]
    return patterns


def _path_allowed(
    path: str, include: str | list[str] | None, exclude: str | list[str] | None
) -> bool:
    include_patterns = _normalize_patterns(include)
    exclude_patterns = _normalize_patterns(exclude)
    if include_patterns and not any(
        fnmatch.fnmatch(path, pat) for pat in include_patterns
    ):
        return False
    if any(fnmatch.fnmatch(path, pat) for pat in exclude_patterns):
        return False
    return True


def _load_submodule_paths(repo_path: str) -> set[str]:
    gitmodules = Path(repo_path) / ".gitmodules"
    if not gitmodules.exists():
        return set()
    paths: set[str] = set()
    for line in gitmodules.read_text(encoding="utf-8").splitlines():
        match = re.match(r"\s*path\s*=\s*(.+?)\s*$", line)
        if match:
            paths.add(match.group(1))
    return paths


def _is_binary_path(path: str) -> bool:
    return Path(path).suffix.lower() in BINARY_EXTENSIONS


def parse_git_log(
    repo_path: str,
    since: str | None = None,
    until: str | None = None,
    max_commits: int | None = None,
    skip_merge_commits: bool = True,
    include: str | list[str] | None = None,
    exclude: str | list[str] | None = None,
) -> list[Commit]:
    args = ["log", "--format=@@@%H|%ai|%s|%P", "--numstat", "--no-renames"]
    if since:
        args.append(f"--since={since}")
    if until:
        args.append(f"--until={until}")
    if max_commits:
        args.append(f"-{max_commits}")

    try:
        output = _git(repo_path, args)
    except subprocess.CalledProcessError as exc:
        message = exc.stderr.strip() or exc.stdout.strip() or str(exc)
        raise RuntimeError(message) from exc
    commits: list[Commit] = []
    current: Commit | None = None
    submodule_paths = _load_submodule_paths(repo_path)
    exclude_patterns = DEFAULT_CONFIG["exclude"] + _normalize_patterns(exclude)

    for raw_line in output.splitlines():
        line = raw_line.rstrip("\n")
        if not line:
            continue
        if line.startswith("@@@"):
            if current and current.files:
                commits.append(current)
            _, payload = line.split("@@@", 1)
            parts = payload.split("|", 3)
            if len(parts) < 4:
                current = None
                continue
            commit_hash, date, message, parents = parts
            if skip_merge_commits and len([p for p in parents.split() if p]) > 1:
                current = None
                continue
            current = Commit(hash=commit_hash, date=date, message=message, files=[])
            continue
        if current is None:
            continue
        if "\t" in line:
            added, deleted, path = line.split("\t", 2)
            if added == "-" or deleted == "-" or _is_binary_path(path):
                continue
            if path in submodule_paths:
                continue
            if _path_allowed(path, include, exclude_patterns):
                current.files.append(path)

    if current and current.files:
        commits.append(current)
    commits.reverse()
    return commits
