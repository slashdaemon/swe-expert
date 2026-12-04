---
name: swe-expert
description: "Software engineering practice reference for writing, changing, reviewing and auditing code with less of it. Use for refactoring and consolidation, deleting dead or duplicate code, test strategy, code review including AI-generated code, codebase audits and hotspot analysis, CI and delivery, reliability, security pitfalls, and AGENTS.md or CLAUDE.md rules. Not for one-line fixes, or Minecraft mod toolchains and porting (use minecraft-mod-expert)."
disable-model-invocation: true
---

# SWE expert: router

**Core laws** (every task):
1. Read before editing. Search for an existing helper, pattern or convention before writing a new one.
2. Smallest diff that does the job. Refactor commits never change behavior; behavior commits never refactor.
3. Put a test net in place first (characterization tests for untested code). Never weaken, skip or re-baseline a test to go green unless it is provably wrong, and say so when you change one.
4. Run it: build, tests, lint, types, the app. Show the output. Report what you did not verify.
5. Prefer deleting and reusing over adding. Before deleting, search code, config, resources and manifests for reflective or string references.
6. Verify every package, import and API exists at the pinned version, from the lockfile, docs or source, never memory.
7. Stay in scope: list other problems, don't fix them silently. Stop and ask before destructive operations (data, history, migrations, production), security-sensitive changes, or after two failures of the same kind.
8. No big-bang rewrites. Use strangler fig, branch by abstraction or expand/contract, each step shippable and revertible.

## The loop

1. **Explore**: README, AGENTS.md/CLAUDE.md, build files, CI; find the code and its tests.
2. **Plan**: files to touch and how you will verify. Ask if requirements are ambiguous or the change is risky.
3. **Test first**: a failing test for new behavior, or characterization tests for legacy code. Confirm it fails.
4. **Code**: minimal change; remove whatever your change made obsolete.
5. **Run** everything relevant and read the output.
6. **Self-review** the diff: duplication of existing helpers, leftovers, weakened tests, secrets, invented imports, unrequested edits.
7. **Commit** small and reversible, refactor separate from behavior.
8. **Report** honestly: what changed, how it was verified, what was not, risks.

## Routing

Read only the file the task needs. Paths are relative to this skill's directory.

| Task | Read |
|---|---|
| Simplify, consolidate, delete dead/duplicate code, refactor safely, legacy code without tests | `references/reduction.md` |
| Writing or reshaping tests, flaky tests, coverage vs mutation, testing ML/LLM or game code | `references/testing.md` |
| Reviewing a diff or PR, especially AI-generated code; writing a PR description | `references/review.md` |
| Auditing a codebase, finding hotspots, tech-debt triage, rewrite-or-not, writing the audit report | `references/audit.md`, then run `python tools/hotspots.py <repo>` |
| Design questions: abstraction, modules, APIs, errors, state, data modeling; correctness traps (time, floats, Unicode, concurrency, distributed calls) | `references/design.md` |
| Security pass: OWASP 2025, secrets, supply chain, injection, LLM apps and MCP servers | `references/security.md` |
| CI/CD, builds, dependencies, releases, flags, performance, caching, migrations, observability, SRE, specs and ADRs | `references/delivery-ops.md` |
| Language/platform idioms and pitfalls: Java/Gradle, TS/JS, Python/ML, Kotlin/Android, embedded, LLM apps, SQL/SQLite, shell | `references/ecosystems.md` (contents line at top; read only your section) |
| Writing AGENTS.md/CLAUDE.md, supervising coding agents, known AI-code failure modes, benchmark claims | `references/agents.md` |

Hotspot script: `python tools/hotspots.py [repo] [--since 1.year] [--top 20]` ranks files by churn × size and shows author counts. Read-only; run it, don't read it.

## Red flags (where to look, not pass/fail)

Functions over ~50 lines or nested deeper than 3; high-churn files over ~500 lines; more than 4 parameters; boolean flag parameters; interfaces with one implementation and no test seam; pass-through layers; commented-out code; TODOs older than a year; dependencies with fewer than 3 call sites; shared code that grew flags and conditionals; tests without assertions; sleeps in tests; remote calls without timeouts.

Figures quoted in the references are directional (single or vendor studies). Thresholds are conversation starters, never mechanical gates.
