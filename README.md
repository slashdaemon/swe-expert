# swe-expert

Source of truth for the **`swe-expert` skill**: language-agnostic software engineering practice for writing,
changing, reviewing and auditing code with less of it (reduction under tests, safe refactoring, testing, review of
AI-generated code, audits, delivery, reliability, security). Built for OpenCode first, works unchanged in Claude Code.
Generic: no project-specific content in the payload.

The installed payload is `SKILL.md` + `references/` + `tools/`. Everything else is repo-only.

**Explicit invocation only.** `disable-model-invocation: true` keeps the description out of the model's skill listing
(about 110 tokens saved on every request), so the agent never loads it by itself. Call it with `@swe-expert` in the
OpenCode TUI, or `/swe-expert` in Claude Code. Known gap: headless `opencode run "@swe-expert ..."`
(OpenCode 2.3.2) does not attach a skill hidden this way, although the TUI does.

## Layout

| Path | Contents | Ships? |
|---|---|---|
| `SKILL.md` | Router: ~450-char description, 8 core laws, the agent loop, routing table, red flags | yes |
| `references/reduction.md` | Deleting, merging, simplifying; safe refactoring; legacy techniques; proving preservation | yes |
| `references/testing.md` | Suite shape, test types, TDD evidence, flakiness, mutation, ML/LLM/game testing | yes |
| `references/review.md` | Review priorities, size, AI-generated code checks | yes |
| `references/audit.md` | Audit process, hotspots, debt triage, report template, rewrite-or-not | yes |
| `references/design.md` | Principles and their misuse, state/errors, APIs/data, correctness traps | yes |
| `references/security.md` | OWASP 2025, secrets, supply chain, LLM apps and MCP servers | yes |
| `references/delivery-ops.md` | CI/CD, releases, flags, DORA, performance, migrations, SRE, specs/ADRs | yes |
| `references/ecosystems.md` | Java/Gradle, TS/JS, Python/ML, Kotlin/Android, embedded, LLM, SQL, shell | yes |
| `references/agents.md` | AI-code failure modes, benchmarks, AGENTS.md/CLAUDE.md authoring, supervision | yes |
| `tools/hotspots.py` | Read-only churn × size ranking with author counts (stdlib) | yes |
| `docs/reference.md` | The full cited handbook the payload is condensed from (sources list lives here) | no |
| `scripts/lint.py` | Budget and routing checks | no |
| `scripts/package.py`, `.github/workflows/release.yml` | Build `dist/swe-expert.skill` from a git ref; publish it on a `v*` tag | no |
| `scripts/skill.ps1`, `scripts/skill.sh` | install / diff / pull / uninstall / status against `~/.claude/skills` | no |
| `evals/triggers.json`, `evals/scenarios.jsonl` | 20-query trigger set (only relevant if the flag is ever removed); 10 scenario prompts with regex checks | no |

## Editing workflow

1. Change facts in `docs/reference.md` first (with a source), then condense into the matching reference.
2. `python scripts/lint.py` must pass.
3. Run the evals in a disposable environment, not your main workstation: scenarios 3× each, prefixed `@swe-expert` in the TUI,
   recording pass rate, files read and input tokens. Accept a change only if pass rate holds and tokens
   don't rise.
4. Record what changed and what was verified in `CHANGELOG.md`.

## Install

From a release: download `swe-expert.skill` from the GitHub release. In the Claude apps, upload it as a skill;
for Claude Code or OpenCode, unzip it into your skills directory (it holds one `swe-expert/` folder).

From a checkout:

```powershell
./scripts/skill.ps1 install     # copy payload -> ~/.claude/skills/swe-expert
./scripts/skill.ps1 diff        # drift between repo and installed copy
./scripts/skill.ps1 pull        # installed copy -> repo
./scripts/skill.ps1 uninstall
```

`link` is disabled: the repo root holds repo-only files that would fill OpenCode's 10-path sample. Note that OpenCode
also scans `~/.claude/skills`, so installing there adds this description to every OpenCode session's listing.

## Budgets

Description 300–500 chars (hard 1,024), no angle brackets or quotes, every trigger in `description`, only portable
frontmatter. SKILL.md body ≤ 3k tokens (now ~1k) with core laws first. At most 10 payload files besides SKILL.md,
each named in SKILL.md. Each reference ≤ 40 KB and ≤ ~5k tokens, with a `Contents:` line when over 100 lines. A
typical task reads the router plus one reference: ≤ ~3k tokens.

## License

MIT, see `LICENSE`. Copyright (c) 2026 The Block Academy LLC.
