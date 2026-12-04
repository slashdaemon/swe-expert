#!/usr/bin/env python3
"""Rank a git repo's files by churn x size (hotspots). Read-only, stdlib only.

usage: python tools/hotspots.py [repo] [--since 1.year] [--top 20] [--include-tests]

Columns: commits touching the file since --since, current LOC (non-blank lines), max indent depth
(complexity proxy), score = commits x LOC, distinct authors (1 = bus factor 1). Deleted files,
binaries, lockfiles, generated and vendored paths are skipped. Diagnostics go to stderr.
"""
import argparse
import collections
import os
import re
import subprocess
import sys

SKIP_DIRS = re.compile(r"(^|/)(node_modules|vendor|third_party|dist|build|out|target|\.gradle|\.venv|venv|__pycache__|\.git)/")
SKIP_FILES = re.compile(
    r"(\.lock|-lock\.json|-lock\.yaml|\.min\.(js|css)|\.map|\.svg|\.png|\.jpe?g|\.gif|\.ico|\.webp|\.pdf|\.zip|\.jar|"
    r"\.tgz|\.gz|\.bin|\.so|\.dll|\.exe|\.class|\.pyc|\.woff2?|\.ttf|\.mp[34]|\.wav|\.ogg)$|(^|/)(go\.sum|Cargo\.lock|"
    r"poetry\.lock|uv\.lock|gradlew(\.bat)?)$",
    re.I,
)
TEST_PATH = re.compile(r"(^|/)(tests?|__tests__|spec|src/test|src/gametest)/|(_test|\.test|\.spec|Test|Tests)\.\w+$")


def git(repo, *args):
    r = subprocess.run(["git", "-C", repo, *args], capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode != 0:
        sys.stderr.write(f"git {' '.join(args)} failed: {r.stderr.strip()}\n")
        sys.exit(2)
    return r.stdout


def measure(path):
    """Return (non-blank LOC, max indent depth) or None for binary/unreadable files."""
    try:
        with open(path, "rb") as f:
            data = f.read(2_000_000)
    except OSError:
        return None
    if b"\0" in data[:8192]:
        return None
    loc, depth = 0, 0
    for line in data.decode("utf-8", "replace").splitlines():
        stripped = line.lstrip(" \t")
        if not stripped:
            continue
        loc += 1
        indent = line[: len(line) - len(stripped)].replace("\t", "    ")
        depth = max(depth, len(indent) // 4)
    return loc, depth


def main():
    ap = argparse.ArgumentParser(description="Rank files by churn x size.")
    ap.add_argument("repo", nargs="?", default=".")
    ap.add_argument("--since", default="1.year", help="git --since value (default 1.year)")
    ap.add_argument("--top", type=int, default=20)
    ap.add_argument("--include-tests", action="store_true", help="rank test files too")
    a = ap.parse_args()

    root = git(a.repo, "rev-parse", "--show-toplevel").strip()
    log = git(root, "log", f"--since={a.since}", "--no-merges", "--format=@@%aE", "--name-only")
    commits = collections.Counter()
    authors = collections.defaultdict(set)
    author, n_commits = None, 0
    for line in log.splitlines():
        if line.startswith("@@"):
            author = line[2:].lower()
            n_commits += 1
        elif line.strip():
            commits[line] += 1
            authors[line].add(author)

    rows = []
    for path, n in commits.items():
        if SKIP_DIRS.search(path) or SKIP_FILES.search(path):
            continue
        if not a.include_tests and TEST_PATH.search(path):
            continue
        m = measure(os.path.join(root, path))
        if not m or m[0] == 0:
            continue
        loc, depth = m
        rows.append((n * loc, n, loc, depth, len(authors[path]), path))
    rows.sort(reverse=True)

    print(f"repo: {root}  since: {a.since}  commits: {n_commits}  files ranked: {len(rows)}")
    if not rows:
        print("no matching files (try a longer --since)")
        return
    print(f"{'score':>8} {'commits':>7} {'loc':>6} {'depth':>5} {'authors':>7}  path")
    for score, n, loc, depth, na, path in rows[: a.top]:
        print(f"{score:>8} {n:>7} {loc:>6} {depth:>5} {na:>7}  {path}")
    print("read: high score = complex AND often changed; depth > 4 suggests nesting to flatten; authors 1 = knowledge risk")


if __name__ == "__main__":
    main()
