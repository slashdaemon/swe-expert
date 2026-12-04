# Delivery, operations and process

Contents: CI/CD · builds and tooling · dependencies · releases and SemVer · feature flags · trunk-based development · DORA · performance · caching · databases and migrations · concurrency and queues · scaling and resilience · observability and SRE · specs, ADRs, estimation, debt · heuristics · checklists

## CI/CD
Every push runs format → lint → types → tests → secret and dependency scans → artifact, ideally in under ~10 minutes. Build once, promote the same artifact through environments. Every green main build is releasable.

## Builds and tooling
Declarative, incremental, cached, hermetic builds (Gradle configuration/build cache, Bazel, Nx/Turborepo, uv). Commit wrappers; pin toolchains (`.nvmrc`, `.python-version`, Gradle toolchains). Formatters (Spotless, Prettier/Biome, Ruff, ktlint), linters (Error Prone, ESLint, detekt, ShellCheck), strict types (TS `strict`, pyright/mypy strict, NullAway), static analysis (CodeQL, Semgrep). **Ratchet**: fail on new violations, burn down old ones. Pre-commit hooks (pre-commit, Husky/lint-staged, lefthook) stay under ~5 s (format, staged lint, secrets); CI stays authoritative. For several related products, one repo per family with shared build convention plugins beats copy-pasted build scripts.

## Dependencies
Commit lockfiles (`pnpm-lock.yaml`, `uv.lock`, Gradle locking + version catalog); grouped automated update PRs; checksum verification; review new dependencies like new code.

## Releases and SemVer
Tag-triggered CI releases, signed artifacts, generated changelogs, rollback path. SemVer: MAJOR breaking, MINOR features, PATCH fixes. Encode platform targets in build metadata (`name-1.4.0+platform-variant.jar`) and keep dependency ranges accurate.

## Feature flags
Flags separate deploy from release, but each is a branch in the code. Give each an owner and an expiry; delete it after rollout. Knight Capital's new code "repurposed a flag that was formerly used to activate the Power Peg code" and lost $460M in about 45 minutes (SEC Release 34-70694, 2013). Never reuse a flag.

## Trunk-based development
"Fewer than three active branches… branches and forks having very short lifetimes (e.g., less than a day) before being merged into mainline" (DORA), linked to higher delivery performance. Hide incomplete work behind flags or branch by abstraction.

## DORA / Accelerate
Throughput (deploy frequency, lead time) and stability (change failure rate, time to restore) improve together; they are not a tradeoff (Forsgren, Humble & Kim). DORA 2025: AI use near-universal (90%) and positively associated with throughput, but "AI adoption does continue to have a negative relationship with software delivery stability". AI amplifies both strong and weak engineering systems.

## Performance
Profile before optimizing (async-profiler/JFR, Chrome DevTools, py-spy, framework profilers). Fix algorithms and data layout before micro-tuning; JMH for JVM microbenchmarks; report p50/p95/p99, not averages. In frame/tick-budgeted loops (games, UI), avoid per-frame allocation, synchronous I/O and O(n²) scans.

## Caching
"There are only two hard things in Computer Science: cache invalidation and naming things" (Karlton). Define key, TTL, invalidation trigger, size bound and stampede protection; measure hit rate.

## Databases and migrations
Index for actual query patterns; verify with `EXPLAIN`. Keep transactions short; never hold one open across a network call. Migrations versioned and forward-only (Flyway, Alembic, Drizzle, `PRAGMA user_version`). Zero-downtime via expand/contract: add nullable column → backfill → switch reads → add constraint → drop old. **Version every persisted format** (files, save data, JSON blobs) and keep tests that load old fixtures forever.

## Concurrency and queues
Structured concurrency (Kotlin coroutines, Java 21 virtual threads, `asyncio.TaskGroup`). Never block event loops or main threads. Queues need dead-lettering, idempotent consumers and depth alerts.

## Scaling and resilience
Scale vertically first; it's simpler. Horizontal scaling for redundancy requires stateless services and externalized state. For GPU inference, batching and bigger GPUs usually beat more nodes. Bounded queues that shed load when full; token buckets; respect upstream limits (429 `retry_after`); exponential backoff with jitter plus a retry budget; idempotency keys so retries and re-runs don't double-apply.

## Observability and SRE
Structured logs with correlation IDs and no secrets; RED (rate, errors, duration) and USE (utilization, saturation, errors) metrics; OpenTelemetry traces; alert on user-felt symptoms, one runbook per alert. SLIs, SLOs and error budgets (1 − SLO): a spent budget means reliability work comes before features. Incidents: assign roles, mitigate first. Blameless postmortems with owned action items. Conway's Law: systems mirror communication structure, so make ownership explicit.

## Specs, ADRs, estimation, debt
- PRDs: problem, users, goals, **non-goals**, metrics. Design docs: context, proposal, alternatives, tradeoffs, rollout and rollback, test plan; reviewed before code because paper is cheapest.
- ADRs (Nygard): context → decision → consequences, kept in the repo, superseded rather than edited. They answer "why is it like this?" for humans and agents.
- Estimate in pieces of a day or less, as ranges, calibrated against past actuals. Adding people to a late project makes it later (Brooks); cut scope, not quality.
- Keep a visible debt register with interest estimates; pay down where interest is highest (hotspots); steady capacity, not "refactor sprints"; CI ratchets to stop new debt.
- Open source hygiene: README with a compatibility table, LICENSE, changelog, SemVer, license compliance for bundled libraries. "Choose Boring Technology" (McKinley).

## Heuristics
Make it work, make it right, make it fast (Beck). Working complex systems evolve from working simple ones (Gall). Learn why a fence is there before removing it (Chesterton). Reversible decisions fast, irreversible ones slowly. The best code is no code.

## Checklist: delivery
- [ ] One-command build from a clean checkout; toolchains pinned
- [ ] CI runs format, lint, types, tests, scans in under ~10 min
- [ ] Lockfiles committed; automated update PRs
- [ ] Releases published by CI from tags; changelog generated
- [ ] Flags have owners and expiry; branches live under 1–2 days

## Checklist: reliability
- [ ] Profiled before optimizing; hot-path benchmarks
- [ ] Caches bounded with invalidation rules
- [ ] Migrations and persisted formats versioned and tested
- [ ] Timeouts, jittered retries, idempotency keys
- [ ] Structured logs, key metrics, alerts with runbooks; SLOs for user-facing services
