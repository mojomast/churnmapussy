from __future__ import annotations

import fnmatch
import subprocess
from dataclasses import dataclass
from pathlib import Path

from .models import Commit


def _git(repo_path: str, args: list[str]) -> str:
    result = subprocess.run(
        ["git", "-C", repo_path, *args],
        check=True,
        capture_output=True,
        text=True,
    )
    return result.stdout


def _path_allowed(path: str, include: str | None, exclude: str | None) -> bool:
    if include and not fnmatch.fnmatch(path, include):
        return False
    if exclude and fnmatch.fnmatch(path, exclude):
        return False
    return True


def parse_git_log(
    repo_path: str,
    since: str | None = None,
    until: str | None = None,
    max_commits: int | None = None,
    skip_merge_commits: bool = True,
    include: str | None = None,
    exclude: str | None = None,
) -> list[Commit]:
    args = ["log", "--format=@@@%H|%ai|%s|%P", "--name-only", "--no-renames"]
    if since:
        args.append(f"--since={since}")
    if until:
        args.append(f"--until={until}")
    if max_commits:
        args.append(f"-{max_commits}")

    try:
        output = _git(repo_path, args)
    except subprocess.CalledProcessError:
        return []
    commits: list[Commit] = []
    current: Commit | None = None

    for raw_line in output.splitlines():
        line = raw_line.strip()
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
        if _path_allowed(line, include, exclude):
            current.files.append(line)

    if current and current.files:
        commits.append(current)
    commits.reverse()
    return commits
