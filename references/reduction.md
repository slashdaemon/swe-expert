# Code reduction and consolidation

Contents: why less · what to delete · merge or keep duplicates · simplification moves · safe refactoring · legacy techniques · proving behavior is preserved · complexity metrics · checklist

## Why less code
Every line costs reading time, tests, attack surface, upgrade work and context tokens. In 39 proprietary codebases, low-health code had up to 15× more defects and 124% longer task time, with worst-case time-in-development up to 9× (Tornhill & Borg, "Code Red", 2022; vendor-affiliated, replication package published). The returns are non-linear: fixing the worst files pays most. AI-era codebases show refactoring (moved lines) falling from 25% to under 10% of changes and copy/paste rising from 8.3% to 12.3% (GitClear 2025, 211M lines, correlational). Consolidation under tests is usually the highest-leverage work in an existing codebase.

## What to delete
- Dead code: unreachable branches, unused exports, commented-out blocks (git remembers).
- Fully rolled-out feature flags; shims for versions no longer shipped.
- Speculative generality: hooks, options and abstractions with no second user.
- Unused dependencies, or ones used for one trivial function.
- Duplicate implementations of the same knowledge; obsolete docs, configs, scripts.

Detection: compiler warnings; `jdeps`; `knip` (TS); `vulture`/Ruff (Python); Android Lint; coverage from realistic runs; `git log` for long-untouched files.

**Caution:** "unused" may still be reached through reflection, DI containers, service loaders, plugin/entrypoint manifests, mixin or annotation targets, config strings, routes, serialized names or external clients (Hyrum's Law). Search code, config and resources. Delete in a separate, revertible commit.

## Duplication: merge or keep?
Merge when copies are the **same knowledge** that must change together (a bug fixed in one must be fixed in all). Keep copies that only look alike but serve different actors or change for different reasons. "Duplication is far cheaper than the wrong abstraction" (Metz). If shared code has grown parameters and conditional paths, the abstraction is wrong: inline it back into callers, let the duplication show what is truly common, then re-extract. Rule of Three before extracting.

## Behavior-preserving simplification moves
Guard clauses instead of nesting; lookup tables instead of conditional dispatch; Inline Function/Class, Remove Middle Man, Collapse Hierarchy (Fowler); standard library over hand-rolled code; fewer config knobs; make things private and delete unused public API; split functions that take boolean flags; prune dependencies (also a supply-chain win, OWASP 2025 A03).

## Safe refactoring discipline
Refactoring changes internal structure "without changing its observable behavior" (Fowler).
1. Safety net of tests first.
2. Tiny steps, each green, each committed.
3. Refactor commits separate from behavior commits (Beck's "two hats"), so review can check "no behavior change" against unchanged test files.
4. Prefer IDE/automated refactorings; they preserve semantics by construction.
5. "Make the change easy (warning: this may be hard), then make the easy change" (Beck).

## Legacy techniques (Feathers: legacy code is code without tests)
- **Characterization tests**: record what the code actually does, bugs included. Change behavior later, deliberately.
- **Golden master / approval tests** for large outputs (reports, rendering, generation). Scrub nondeterminism (time, seeds, ordering) first.
- **Seams; Sprout Method/Class; Wrap Method**: put new code in new, tested units.
- **Strangler fig**: a facade in front; replace pieces until the old path can be deleted.
- **Parallel change (expand/contract)**: add the new form, migrate callers and data, remove the old. Each step ships and reverts alone. Mandatory for schemas and public APIs.
- **Branch by abstraction**: abstraction → new implementation → switch → delete the old (often the abstraction too).
- **Shadow traffic**: run old and new side by side, compare outputs.

## Proving behavior is preserved
Same tests green before and after with unchanged test files; empty golden diffs; mutation testing on the changed code to show the net catches changes; benchmarks for hot paths; production error rates and SLOs across the deploy; artifact diffs (jar/bundle contents); net LOC and dependency count in the PR.

## Complexity metrics
Cyclomatic counts paths (sizes tests; over-penalizes flat switches). Cognitive complexity penalizes nesting and tracks readability better. LOC is crude but predictive. Churn × complexity is the most actionable because it weights complexity by how often you pay for it (`tools/hotspots.py`). Goodhart's Law: metrics find where to look; never use them as pass/fail on design.

## Checklist: reduction PR
- [ ] Characterization/golden tests pass before the change
- [ ] Refactor commits contain no behavior change; test files unchanged
- [ ] Deletions checked against reflection, config, manifests, external callers
- [ ] Net LOC and dependency count reported
- [ ] Safety net validated (mutation or golden diff); single-revert rollback
