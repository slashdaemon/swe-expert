# Auditing an existing codebase

Contents: process · hotspot analysis · debt classification and priority · writing findings · report structure · rewrite or not · checklist

Base every finding on evidence: location, evidence, impact, fix, effort, risk. Prefer findings that reduce code.

## Process
1. **Orient**: README, AGENTS.md/CLAUDE.md, build files, CI config, changelog. Build and test from a clean checkout; whether that works is finding #1.
2. **Map the architecture**: modules, entry points (main, routes, CLI commands, plugin/entrypoint manifests, cron jobs, bot commands), dependency graph (jdeps, dependency-cruiser, pydeps). Flag cycles and layering violations.
3. **Hotspots**: run `python tools/hotspots.py <repo>` (below).
4. **Dependencies**: unused (knip, deptry, Gradle dependency-analysis plugin), outdated, vulnerable (OSV-Scanner, `npm audit`, `pip-audit`).
5. **Test health**: coverage on hotspots, flakes, runtime, assertion quality, a mutation sample.
6. **Build health**: time, reproducibility, warnings, number of build scripts per target (matrix sprawl), whether CI publishes releases.
7. **Security**: secrets scan over full git history (gitleaks/trufflehog), OWASP pass, trust boundaries (client input, webhooks, bot input, tool arguments), CVEs. See `references/security.md`.
8. **Quality scan**: dead code, duplication (PMD CPD, jscpd), complexity outliers.
9. **Docs and ops**: README accuracy against the code, runbooks, logs.

## Hotspot analysis (Tornhill, Your Code as a Crime Scene; Software Design X-Rays)
Most cost sits in code that is both complex and frequently changed; complex code nobody touches can wait.
`python tools/hotspots.py <repo> [--since 1.year] [--top 20]` prints commits, LOC, max indent depth, score (commits × LOC) and author count per file. Manual equivalent:
```bash
git log --since=1.year --format= --name-only | grep -v '^$' | sort | uniq -c | sort -rn | head -30
```
Also check **knowledge distribution** (one author on a hotspot = bus factor 1) and **temporal coupling** (files that always change together without a code dependency: a hidden dependency or a split concept).

## Debt classification and priority
Fowler's quadrant (reckless/prudent × deliberate/inadvertent) classifies origin. Type it: design, code, test, build, dependency, docs, infra. Debt is fine if repaid (Cunningham); the interest is the extra cost of every change, which is why hotspot debt matters most. Prioritize impact against effort: quick wins first (delete dead code, drop unused deps, add CI), then planned big bets (split a god class in a hotspot), plus opportunistic fixes in files you touch anyway. Security criticals jump the queue.

## Writing findings
Bad: "Loot code quality is poor."
Good: "`LootManager.java` (1,240 lines; changed in 38 of the last 50 commits) mixes persistence, rolling and events. Extract a pure `LootRoller` behind characterization tests capturing rolls for 200 seeded containers. Expected −300 LOC and a unit-testable core. Effort M; risk low."

## Report structure
1. Executive summary: top risks, quick wins, overall health
2. Scope and method: commit SHA, tools and versions
3. Architecture map
4. Hotspot table
5. Findings: ID, severity, location, evidence, fix, effort, risk
6. Reduction opportunities with estimated LOC removed
7. Test and build health
8. Security
9. Now / Next / Later roadmap of behavior-preserving, shippable steps
10. Appendix: commands run and raw metrics

## Rewrite or not
The from-scratch rewrite is "the single worst strategic mistake" (Spolsky): old code embodies years of fixes. Prefer strangler fig, branch by abstraction, expand/contract (`references/reduction.md`). A rewrite is justified only when the platform is dead, the code is small, behavior is pinned by tests or a spec, or the domain fundamentally changed. Even then, run old and new in parallel and compare. Rewrite one module at a time, never the whole system.

## Checklist: audit
- [ ] Clean-checkout build and test result recorded
- [ ] Architecture and dependency graph; cycles listed
- [ ] Top-10 hotspots with churn and complexity
- [ ] Dead code, duplication, unused deps quantified
- [ ] Full-history secrets scan; CVEs listed
- [ ] Findings have evidence, impact, fix, effort, risk; roadmap is incremental
