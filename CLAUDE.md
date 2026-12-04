# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

This repo is the **versioned source of truth for the `swe-expert` skill** (OpenCode first, Claude Code second). The
installed payload is `SKILL.md` + `references/` + `tools/`; `docs/`, `scripts/` and `evals/` are repo-only. Layout and
budgets: `README.md`.

## Commands

```powershell
python scripts/lint.py               # the only automated check; exit 1 = fail, prints a size table
./scripts/skill.ps1 diff|pull        # drift between repo and ~/.claude/skills/swe-expert; pull captures in-place edits
./scripts/skill.ps1 install|status   # copy payload out / show what is installed (`link` is refused by design)
python tools/hotspots.py <repo> [--since 1.year] [--top 20]   # the shipped tool; read-only, stdlib
```

`scripts/skill.sh` is the POSIX twin of `skill.ps1`. There is no test suite: lint plus the evals are the gate.

## Editing flow

1. Change facts in `docs/reference.md` first, with a source, then condense into the matching `references/*.md`.
2. `python scripts/lint.py` must pass. Beyond budgets it fails on: a payload file not named in the SKILL.md body,
   a backticked `references/…` or `tools/…` path that doesn't exist, a reference over 100 lines without a
   `Contents:` line near the top, `${CLAUDE_SKILL_DIR}` or `$ARGUMENTS` in a reference (OpenCode doesn't
   substitute them), frontmatter keys other than `name`, `description`, `disable-model-invocation`, `metadata`.
3. Evals (disposable environment, never the main workstation): each line of `evals/scenarios.jsonl` is `{id, route, prompt, must[], must_not[]}` with
   regex checks. Run each 3× prefixed `@swe-expert` in the TUI; accept a change only if pass rate holds and input
   tokens don't rise. `evals/triggers.json` matters only if the invocation flag is ever removed.
4. Record what changed and what was verified in `CHANGELOG.md`.

## Releasing

1. Add the `CHANGELOG.md` entry and push main.
2. Tag with an annotated tag whose subject is the release title and whose body is the Markdown release notes:
   `git tag -a --cleanup=verbatim vX.Y.Z -F notes.txt && git push origin vX.Y.Z` (without `--cleanup=verbatim`
   git drops `#` headings as comments).
3. `.github/workflows/release.yml` lints the tag, builds `dist/swe-expert.skill` with `python -I scripts/package.py
   <ref>` (from git, not the working tree; same commit gives the same bytes) and publishes it with its `.sha256`.

Semver on the payload: major = a path or routing change that breaks layout, minor = new content, patch = fixes.

## Rules

- **Edit the repo, not the installed copy.** `scripts/skill.ps1 diff`, then `pull` if it was edited in place.
- **Run `python scripts/lint.py` after every change.** It enforces the budgets and that SKILL.md names every
  payload file (OpenCode advertises only 10 paths on load and never re-attaches a skill after compaction).
- **The description stays 300–500 characters**, holds every trigger, no angle brackets or double quotes, no
  `when_to_use` or other Claude-Code-only frontmatter. `name` stays `swe-expert` (= directory = OpenCode id).
- **Keep `disable-model-invocation: true`.** The skill is called explicitly (`@swe-expert`), never auto-loaded; the
  choice keeps the description off every request. It hides the skill from headless `opencode run`.
- **SKILL.md routes.** Core laws first, then loop, routing table, red flags. New content goes into a reference,
  never the router, and a new file needs a routing row (the payload is at the 10-file limit: merge before adding).
  Payload paths are written relative to the skill directory.
- **Generic only.** No project-, company- or repo-specific content anywhere in this public repo; those belong in each project's own
  CLAUDE.md/AGENTS.md. Minecraft toolchain content belongs to minecraft-mod-expert.
- **Keep only what an agent would get wrong.** Procedures, checklists, thresholds and sourced figures; no textbook
  definitions. Every statistic keeps a short inline attribution; full sources stay in `docs/reference.md`.
- **`tools/hotspots.py` stays stdlib-only and read-only**, and counts against the 10-file payload limit.
- **No live evals on the main workstation.** Agent runs go to a disposable machine or VM.
- **Commits** carry no `Co-Authored-By: Claude` trailer.
