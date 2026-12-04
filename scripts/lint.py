#!/usr/bin/env python3
"""Check the swe-expert payload against the token-efficiency budgets. Repo-only; stdlib only.

usage: python scripts/lint.py        exit 0 = pass, 1 = fail; prints a size table either way
"""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NAME = "swe-expert"
PAYLOAD_DIRS = ["references", "tools"]
MAX_FILES = 10          # OpenCode advertises 10 sampled paths on load
MAX_REF_BYTES = 40_000  # one OpenCode read (50 KiB cap) with margin
MAX_REF_TOKENS = 5_000
MAX_BODY_TOKENS = 3_000
DESC_MIN, DESC_TARGET, DESC_HARD = 300, 500, 1024

errors, warnings = [], []


def tok(n_bytes):
    return n_bytes // 4


def read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def check_skill():
    text = read(os.path.join(ROOT, "SKILL.md"))
    m = re.match(r"---\n(.*?)\n---\n(.*)", text, re.S)
    if not m:
        errors.append("SKILL.md: missing frontmatter")
        return ""
    fm, body = m.groups()
    keys = {}
    for line in fm.splitlines():
        km = re.match(r'^([a-z-]+): "(.*)"$', line) or re.match(r"^([a-z-]+): (.*)$", line)
        if not km:
            errors.append(f"SKILL.md frontmatter: line is not a single-line key: value: {line[:60]!r}")
            continue
        keys[km.group(1)] = km.group(2)
    extra = set(keys) - {"name", "description", "disable-model-invocation", "metadata"}
    if extra:
        errors.append(f"SKILL.md frontmatter: non-portable keys {sorted(extra)}")
    if keys.get("name") != NAME or os.path.basename(ROOT) != NAME:
        errors.append(f"name must be {NAME!r} and match the directory (got {keys.get('name')!r}, dir {os.path.basename(ROOT)!r})")
    desc = keys.get("description", "")
    if '"' in desc or "\\" in desc:
        errors.append("description: no double quotes or backslashes (keeps the YAML trivially valid)")
    if "<" in desc or ">" in desc:
        errors.append("description: no angle brackets")
    if len(desc) > DESC_HARD:
        errors.append(f"description: {len(desc)} chars > hard {DESC_HARD}")
    elif not DESC_MIN <= len(desc) <= DESC_TARGET:
        warnings.append(f"description: {len(desc)} chars outside target {DESC_MIN}-{DESC_TARGET}")
    body_tokens = tok(len(body.encode("utf-8")))
    if body_tokens > MAX_BODY_TOKENS:
        errors.append(f"SKILL.md body ~{body_tokens} tok > {MAX_BODY_TOKENS}")
    print(f"description: {len(desc)} chars   SKILL.md body: ~{body_tokens} tok")
    return body


def check_payload(body):
    files = []
    for d in PAYLOAD_DIRS:
        for dp, dns, fns in os.walk(os.path.join(ROOT, d)):
            dns[:] = [x for x in dns if x != "__pycache__"]
            for fn in fns:
                files.append(os.path.relpath(os.path.join(dp, fn), ROOT).replace(os.sep, "/"))
    files.sort()
    if len(files) > MAX_FILES:
        errors.append(f"payload has {len(files)} files besides SKILL.md > {MAX_FILES}")
    for rel in files:
        if os.path.basename(rel).startswith("."):
            errors.append(f"{rel}: dotfile in payload")
        size = os.path.getsize(os.path.join(ROOT, rel))
        print(f"  {tok(size):>6} tok  {size:>7} B  {rel}")
        if rel not in body:
            errors.append(f"{rel}: not named in SKILL.md")
        if size > MAX_REF_BYTES:
            errors.append(f"{rel}: {size} B > {MAX_REF_BYTES}")
        if rel.endswith(".md"):
            text = read(os.path.join(ROOT, rel))
            if tok(size) > MAX_REF_TOKENS:
                warnings.append(f"{rel}: ~{tok(size)} tok > target {MAX_REF_TOKENS}")
            if text.count("\n") > 100 and "Contents:" not in text[:600]:
                errors.append(f"{rel}: >100 lines without a 'Contents:' line near the top")
            for bad in ("${CLAUDE_SKILL_DIR}", "$ARGUMENTS"):
                if bad in text:
                    errors.append(f"{rel}: contains {bad} (not substituted on OpenCode)")
            for ref in re.findall(r"`(references/[\w./-]+|tools/[\w./-]+)`", text):
                if not os.path.exists(os.path.join(ROOT, ref)):
                    errors.append(f"{rel}: names missing file {ref}")
    for ref in re.findall(r"`(references/[\w./-]+|tools/[\w./-]+)", body):
        if not os.path.exists(os.path.join(ROOT, ref)):
            errors.append(f"SKILL.md: names missing file {ref}")


def main():
    body = check_skill()
    check_payload(body)
    for w in warnings:
        print("WARN ", w)
    for e in errors:
        print("ERROR", e)
    print("lint:", "FAIL" if errors else "PASS")
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
