# Changelog

## 1.0.0 — first public release

- MIT License (The Block Academy LLC). Removed project-specific context from the handbook and repo docs.
- Added `scripts/package.py` and a tag-triggered release workflow that publishes `swe-expert.skill` with its sha256.
- Payload unchanged from 2026.11.30.

## 2026.11.30 — explicit invocation only

- Added `disable-model-invocation: true`: the skill loads only via `@swe-expert` (OpenCode) or
  `/swe-expert` (Claude Code); its description no longer rides on every request (~110 tokens).
- Eval on a Linux test machine, an OpenCode 2.3.2 build, DeepSeek V4.1 Flash, empty project:
  - Without the flag, auto-trigger: recall 1/10, false positives 0/10 (agent explored the empty repo instead).
  - Without the flag, `@swe-expert` in headless `run`: skill attached 21/22, right reference read 10/10, scenarios
    7/10 (two fails were the empty repo, one an attach miss).
  - With the flag: TUI `@swe-expert` attaches and routes correctly; headless `run "@swe-expert ..."` does not attach.
    That contradicts OpenCode's docs ("can still be loaded explicitly by ID").

## 2026.11.30 — initial skill

- Condensed `docs/reference.md` (~60 KB, ~15k tokens) into a ~1k-token router plus nine references of 0.9–1.7k
  tokens each, and `tools/hotspots.py`. Dropped project-specific context, the reading list and the URL list from the
  payload; Minecraft toolchain content handed off to minecraft-mod-expert.
- Added `scripts/lint.py` (budgets, routing coverage), install scripts (copy only), trigger and scenario evals.
- Verified: lint passes; `tools/hotspots.py` run against a sibling repo. Not yet verified: trigger and scenario
  evals on OpenCode and Claude Code.
