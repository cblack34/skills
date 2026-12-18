"""Rank hotspots and cut a repository into review partitions.

Usage: python3 map_repo.py <repo> [--rev HEAD] [--src <dir>] [--max-lines 2000] [--since "12 months ago"]
Reads history from <repo> at --rev; counts lines in <dir> (default <repo>), a checkout of that revision.
Prints JSON: source partitions, then test partitions, each sorted by hotspot score with a rank_in_kind.
A partition holds about --max-lines lines; a single larger file stays whole.
"""

import argparse
import json
import os
import subprocess
from collections import Counter
from pathlib import PurePosixPath

SOURCE_SUFFIXES = {".py", ".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs"}
TEST_MARKERS = ("tests", "test", "__tests__")


def is_test(path: str) -> bool:
    p = PurePosixPath(path)
    name = p.name
    return (
        any(part in TEST_MARKERS for part in p.parts[:-1])
        or name.startswith("test_")
        or name.endswith("_test.py")
        or ".test." in name
        or ".spec." in name
    )


def partition(files: dict[str, int], max_lines: int) -> list[list[str]]:
    """Group files by directory; split a directory over max_lines into its children."""

    def walk(paths: list[str], depth: int) -> list[list[str]]:
        if sum(files[p] for p in paths) <= max_lines:
            return [sorted(paths)]
        here = sorted(p for p in paths if len(PurePosixPath(p).parts) == depth + 1)
        children: dict[str, list[str]] = {}
        for p in paths:
            parts = PurePosixPath(p).parts
            if len(parts) > depth + 1:
                children.setdefault(parts[depth], []).append(p)
        groups = [g for c in sorted(children) for g in walk(children[c], depth + 1)]
        chunk: list[str] = []
        for p in here:
            if chunk and sum(files[c] for c in chunk) + files[p] > max_lines:
                groups.append(chunk)
                chunk = []
            chunk.append(p)
        if chunk:
            groups.append(chunk)
        return groups

    src = [p for p in files if not is_test(p)]
    tests = [p for p in files if is_test(p)]
    return [g for side in (src, tests) if side for g in walk(side, 0)]


def summarize(files: dict[str, int], churn: Counter[str], max_lines: int) -> list[dict[str, object]]:
    def score(group: list[str]) -> int:
        return sum(files[p] * churn[p] for p in group)

    groups = sorted(partition(files, max_lines), key=lambda g: (is_test(g[0]), -score(g)))
    out: list[dict[str, object]] = []
    rank = Counter[str]()
    for group in groups:
        kind = "test" if is_test(group[0]) else "source"
        out.append(
            {
                "root": os.path.commonpath([str(PurePosixPath(p).parent) for p in group]) or ".",
                "kind": kind,
                "rank_in_kind": rank[kind],
                "lines": sum(files[p] for p in group),
                "score": score(group),
                "files": group,
            }
        )
        rank[kind] += 1
    return out


def git(repo: str, *args: str) -> str:
    return subprocess.run(["git", "-C", repo, *args], check=True, capture_output=True, text=True).stdout


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("repo")
    ap.add_argument("--rev", default="HEAD")
    ap.add_argument("--src")
    ap.add_argument("--max-lines", type=int, default=2000)
    ap.add_argument("--since", default="12 months ago")
    a = ap.parse_args()
    src = a.src or a.repo
    files: dict[str, int] = {}
    for path in git(a.repo, "ls-tree", "-r", "-z", "--name-only", a.rev).split("\0"):
        if PurePosixPath(path).suffix in SOURCE_SUFFIXES:
            with open(os.path.join(src, path), encoding="utf-8", errors="replace") as f:
                files[path] = sum(1 for _ in f)
    log = git(a.repo, "log", f"--since={a.since}", "--relative", "-z", "--name-only", "--format=", a.rev)
    churn = Counter(path for path in log.split("\0") if path in files)
    print(json.dumps(summarize(files, churn, a.max_lines), indent=2))


if __name__ == "__main__":
    main()
