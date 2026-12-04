# The Software Engineering Master Reference: Building Great Software with Less Code

Great software comes from code that is small, simple and checked by tests, changed in small reversible steps and verified by running it. Whoever writes the code, human or AI agent, the biggest gains usually come from deleting, merging and simplifying code while proving that behavior stays the same.

## TL;DR

- **Less code that you can verify beats more code.** Unhealthy code had up to 15× more defects and 124% longer development time in a 39-codebase study (Tornhill & Borg, "Code Red", 2022). AI-era codebases show falling refactoring and rising copy/paste (GitClear, 211M changed lines). So consolidation under characterization tests is the highest-leverage work in most existing codebases.
- **Verification is the job.** Small diffs, tests written or run before changes, CI gates and code review aimed at understanding catch what neither humans nor agents catch alone. Agents fail predictably: hallucinated packages, insecure defaults, duplication, over-engineering, unverified claims of success.
- **Audit by evidence, then improve step by step.** Map the architecture. Find hotspots with churn × complexity. Rank fixes by impact against effort. Refactor through the strangler fig and expand/contract patterns rather than rewrites. Encode rules in CLAUDE.md/AGENTS.md and checklists.

## Table of Contents
0. How to Use This Document · 1. Foundational Principles · 2. Code Reduction and Consolidation · 3. Pitfalls and Anti-Patterns · 4. Testing · 5. Automation and Delivery · 6. Scaling and Reliability · 7. Code Review · 8. Auditing Existing Codebases · 9. AI Coding Agents · 10. Ecosystems (extensible) · 11. Process and Judgment · 12. Reading List · 13. Caveats

---

## 0. How to Use This Document

**AI agent:** "Rules of thumb", "Red flags" and "Checklist" blocks are things you can act on. Apply §2, §8 and §9 when critiquing a codebase. **Humans:** each rule carries its *why*. If you understand the reason, you know when to break the rule. **Extension:** every §10 subsection follows *Idioms → Tooling → Pitfalls → Testing → Review checklist*. Append new languages as §10.N (template in §10.9).

---

## 1. Foundational Principles

### 1.1 Simplicity
Ousterhout (*A Philosophy of Software Design*) defines complexity as anything in a system's structure "that makes it hard to understand and modify." It shows up as change amplification, cognitive load and unknown unknowns. Brooks ("No Silver Bullet") separates *essential* from *accidental* complexity, and the goal is to drive accidental complexity toward zero. Hickey ("Simple Made Easy") separates *simple* (not intertwined) from *easy* (familiar). **Why:** every line is a liability that has to be read, tested, secured and migrated.

### 1.2 Readability
Write for a reader arriving cold, including an agent with a limited context window. Keep each function at one level of abstraction, use guard clauses instead of deep nesting, and let a formatter enforce style so nobody debates it.

### 1.3 Cohesion, coupling, modularity
Things that change together should live together, and modules should know little about each other's internals. Parnas (1972) argued for decomposing around **design decisions likely to change** (information hiding). Ousterhout's **deep modules** hide a lot behind a simple interface. **Shallow modules** (pass-through wrappers, one-method classes) add interface cost and hide nothing.

### 1.4 Abstraction and over-abstraction
An abstraction is a bet about which variations the future will bring. Sandi Metz: "duplication is far cheaper than the wrong abstraction." Her diagnosis: "If you find yourself passing parameters and adding conditional paths through shared code, the abstraction is incorrect." Her remedy: "re-introduce duplication and let it show you what's right."\[1\] All abstractions leak (Spolsky).
**Rules of thumb:** Rule of Three. You should be able to state the contract in one sentence with no "and also".\[2\] Boolean flag parameters mean you should split the function. An interface with a single implementation and no test seam is ceremony.

### 1.5 Naming
Name by domain role (`overdueInvoices`, not `list2`), make length proportional to scope, and avoid `Manager/Helper/Util/Data`. If you cannot name something, its responsibility is unclear.

### 1.6 SOLID, DRY, KISS, YAGNI, and their misapplications
| Principle | Real meaning | Misapplication |
|---|---|---|
| SRP | One *reason to change* (actor) | Dozens of one-method classes |
| OCP | Extension at *known* variation points | Plugin systems for things that never vary |
| LSP | Subtypes honor contracts | Inheritance for code reuse |
| ISP | Depend only on what you use | An interface per method |
| DIP | Abstractions at boundaries (I/O, vendors) | A DI container and interface for every class |
| DRY | One authoritative representation of each piece of *knowledge* | Merging code that merely looks alike |
| KISS / YAGNI | Simplest thing; no speculative features | Excuse to skip error handling, tests or security |

### 1.7 Functional vs OO
**Functional core, imperative shell** (Gary Bernhardt): keep logic pure over immutable data and push I/O to the edges, which makes it testable and safe for concurrency. OO suits *stateful* resources that have invariants. Model states with sum types (sealed classes, discriminated unions) and handle them exhaustively.

### 1.8 Error handling
Validate at boundaries and trust types in the core. Never swallow exceptions. Catch only what you can handle, and log once at the layer that decides what to do. Model *expected* failures in types (`Result`, `Optional`) and let *bugs* crash with context. OWASP Top 10:2025 added **A10 Mishandling of Exceptional Conditions** (errors that leak data, fail open, or leave state half-changed).\[3\]\[4\] Make operations atomic or compensating.

### 1.9 Immutability and state
Shared mutable state causes most concurrency bugs. Default to immutable data (records, `val`, `readonly`, frozen dataclasses). Keep **one source of truth** per fact and derive the rest. Make illegal states unrepresentable (Minsky):
```ts
// Bad: 8 representable states, 3 legal
type S = { loading: boolean; data?: T; error?: Error };
// Good
type S = { kind: "loading" } | { kind: "ok"; data: T } | { kind: "err"; error: Error };
```

### 1.10 API and interface design
**Hyrum's Law:** "With a sufficient number of users of an API, all observable behaviors of your system will be depended on by somebody." Expose as little as possible. Make APIs easy to use correctly and hard to misuse: typed IDs, no positional booleans, consistent errors, pagination and idempotency. Version deliberately and migrate with expand/contract (§2.6). Prefer strict validation with clear errors over Postel-style leniency.

### 1.11 Data modeling
Data outlives code. Enforce invariants in the schema (NOT NULL, UNIQUE, FK, CHECK). Normalize by default and denormalize for measured read paths. Store UTC instants, plus the zone where intent matters. Store money as integer minor units or decimal.

### 1.12 Documentation and comments
Comments explain **why** (intent, constraints, rejected alternatives), never *what*. Write the interface comment first; if it's hard to write, the design is wrong. Keep docs in the repo so they change in the same PR. Delete stale docs.

**Checklist: Foundations**
- [ ] Each module's purpose fits in one sentence; boundaries follow likely change
- [ ] No pass-through layers, single-implementation interfaces or flag parameters
- [ ] Illegal states unrepresentable; one source of truth per fact
- [ ] Errors handled meaningfully or propagated with context
- [ ] Comments explain *why*

---

## 2. Code Reduction and Consolidation (Core Theme)

### 2.1 Why less is better
Every line costs reading time, tests, attack surface, upgrade friction and context-window tokens. Tornhill & Borg's "Code Red" (39 proprietary codebases, 30,737 files) found low-quality ("Alert") code had up to **15× more defects** and **124% longer** task development time than healthy code, with maximum time-in-development up to 9× longer.\[5\]\[6\]\[7\] The returns are *non-linear*, so fixing the worst files pays most. (This is vendor-affiliated research from CodeScene, but a replication package is published.)\[6\]\[8\]

### 2.2 What to delete
Dead code (unreachable branches, unused exports, commented-out blocks, because git remembers), fully rolled-out flags, shims for versions you no longer ship, speculative generality, unused dependencies or ones used for one trivial function, duplicate implementations of the same knowledge, and obsolete docs, configs and scripts.
**Detection:** compiler warnings; `jdeps`; `knip` (TS); `vulture`/Ruff (Python); Android Lint; coverage from realistic runs; `git log` for long-untouched files.
**Caution:** "unused" can still be reached through reflection, mixin targets, service loaders, config strings, `fabric.mod.json` entrypoints, manifests or external clients (Hyrum's Law). Search code, config and resources, then delete in a separate, revertible commit.

### 2.3 Duplication: merge or keep?
Merge when the copies are the **same knowledge** that must change together (a bug fixed in one must be fixed in all). Keep copies that only look alike but serve different actors. If shared code has grown flags and conditionals, inline it back into callers (Metz) and re-extract what is truly common.\[9\]

### 2.4 Behavior-preserving simplification moves
Guard clauses; lookup tables instead of conditional dispatch; Fowler's *Inline Function/Class*, *Remove Middle Man*, *Collapse Hierarchy*; standard library over hand-rolled code; fewer config knobs; make things private and delete unused public API; prune dependencies (OWASP 2025 **A03 Software Supply Chain Failures**).\[10\]

### 2.5 Safe refactoring discipline
Fowler: refactoring changes internal structure "without changing its observable behavior."
1. Put a safety net of tests in place first.
2. Take tiny steps, each green, and commit each.
3. **Keep refactor commits separate from behavior commits** (Beck's "two hats"), so reviewers can verify "no behavior change" with unchanged tests.
4. Prefer IDE automated refactorings, which preserve semantics by construction.
5. Beck: "make the change easy (warning: this may be hard), then make the easy change."

### 2.6 Legacy techniques
Feathers (*Working Effectively with Legacy Code*) defines legacy code as code without tests.
- **Characterization tests** record what the code *actually* does, bugs included. Change behavior only later, deliberately.
- **Golden master / approval tests** for complex outputs (worldgen, loot, rendering). Scrub nondeterminism first.
- **Seams**, *Sprout Method/Class*, *Wrap Method*: add new code in new, tested units.
- **Strangler Fig** (Fowler): put a facade in front and replace pieces until the old system can be deleted.
- **Parallel Change / Expand–Contract:** add the new form, migrate callers and data, remove the old. Each step can ship and be reverted. Mandatory for schemas and public APIs.
- **Branch by Abstraction:** abstraction → new implementation → switch → delete the old implementation (and often the abstraction).
- **Shadow traffic:** run old and new paths side by side and compare outputs.

### 2.7 Proving outcomes are preserved
Same tests green before and after (unchanged test files); empty golden diffs; **mutation testing** to prove the net catches changes (§4.6); benchmarks for hot paths; production error rates and SLOs compared across the deploy; artifact diffs (e.g., jar contents); net LOC reported in the PR.

### 2.8 Complexity metrics and limits
Cyclomatic (McCabe) counts paths, which helps size tests, but it over-penalizes flat switches. Cognitive complexity (SonarSource) penalizes nesting and tracks readability better. LOC is crude but predictive. **Churn × complexity** is the most actionable because it weights complexity by how often you pay for it (§8.2). Goodhart's Law applies: use metrics to *find* where to look, never as pass/fail on design.

**Red flags:** functions over ~50 lines or nesting deeper than 3; high-churn files over ~500 lines; more than 4 parameters; commented-out code; TODOs older than a year; dependencies with fewer than 3 call sites.

**Checklist: Reduction PR**
- [ ] Characterization/golden tests pass before the change
- [ ] Refactor commits contain no behavior change; tests unchanged
- [ ] Deletions checked against reflection, config, mixins, manifests, external callers
- [ ] Net LOC and dependency count reported
- [ ] Safety net validated (mutation or golden diff); single-revert rollback

---

## 3. Pitfalls and Anti-Patterns

### 3.1 Smells and architectural anti-patterns
Code smells (Fowler & Beck): Long Function, Large Class, Divergent Change, Shotgun Surgery, Feature Envy, Primitive Obsession, Middle Man, Speculative Generality, Global/Mutable Data. Architectural: Big Ball of Mud, God Object, Distributed Monolith, Golden Hammer, Lava Flow, package cycles.

### 3.2 Concurrency
Data races; deadlocks (keep a consistent lock order); check-then-act (`containsKey`+`put` → `putIfAbsent`); non-atomic read-modify-write; visibility bugs (use `volatile`/atomics); thread-confined APIs used off-thread (Minecraft server thread, Android main thread); unawaited promises; unbounded task creation. **Rule:** share immutable data, or confine mutable data to one thread or actor.

### 3.3 Correctness traps
- **Off-by-one:** half-open `[start, end)` (Dijkstra EWD831). Test 0, 1 and many.
- **Time:** UTC instants; DST days run 23 or 25 hours; monotonic clocks for durations; inject clocks.
- **Floating point:** `0.1+0.2≠0.3`; compare with tolerance; no float money; NaN≠NaN.
- **Unicode:** explicit UTF-8 (Java's default charset varied by platform before JDK 18); length ≠ bytes ≠ graphemes; `Locale.ROOT` for case operations.
- **Null:** Hoare's "billion-dollar mistake". Use nullable types (Kotlin, TS strict, NullAway) and validate at boundaries.
- **Resource leaks:** try-with-resources/`use`/context managers; unregister listeners; bound every cache.

### 3.4 Premature optimization and generalization
Knuth: "premature optimization is the root of all evil. **Yet we should not pass up our opportunities in that critical 3%.**" Measure first. Premature *generalization* is the more common sin today, especially in AI-generated code.

### 3.5 Fallacies of distributed computing
The network is reliable, latency is zero, bandwidth is infinite, the network is secure, topology doesn't change, there is one administrator, transport cost is zero, the network is homogeneous. Every remote call needs a timeout, bounded retry with jitter, idempotency and a partial-failure plan. This covers WebRTC signaling, Discord gateways, LLM APIs and Tailscale-linked GPU boxes.

### 3.6 Security
**OWASP Top 10:2025:** A01 Broken Access Control (now including SSRF), A02 Security Misconfiguration, A03 Software Supply Chain Failures (new), A04 Cryptographic Failures, A05 Injection, A06 Insecure Design, A07 Authentication Failures, A08 Software or Data Integrity Failures, A09 Security Logging & Alerting Failures, A10 Mishandling of Exceptional Conditions (new).\[11\]\[12\]
- **Injection:** parameterized queries; argv arrays for subprocesses; context-aware output encoding.
- **Secrets:** never in code, git history, logs, client bundles or jars. Scan in pre-commit (gitleaks/trufflehog). Rotate on exposure, because deleting the commit isn't enough.
- **Access control:** deny by default, enforced server-side. In Minecraft, validate every client packet (reach, ownership, permissions).
- **Supply chain:** lockfiles, pinning, minimal deps, Renovate/Dependabot, vetting new deps; watch for typosquats and hallucinated names (§9.1).
- **Deserialization** of untrusted data (Java serialization, pickle, unsafe YAML) means remote code execution. **Crypto:** vetted high-level libraries only.

### 3.7 Configuration drift
Hand edits make environments diverge. Fix with config as code, immutable images, one artifact promoted through environments, startup config validation (reject unknown keys), and drift checks (`terraform plan`, packwiz index vs server contents).

**Checklist: Pitfalls**
- [ ] UTC storage, monotonic durations, injectable clock; no float money
- [ ] Explicit UTF-8; locale-independent operations
- [ ] Every remote call: timeout + bounded retry + idempotency
- [ ] No secrets in repo, history or artifacts; scanning on
- [ ] Queries and commands parameterized; resources closed deterministically

---

## 4. Testing

### 4.1 Why
Tests are an executable spec, the safety net that makes deletion safe, and design feedback (hard to test usually means badly coupled). For agents they are the **external oracle** that keeps working however full the context gets.

### 4.2 Pyramid, trophy, honeycomb
The **pyramid** (Cohn; Fowler's "Practical Test Pyramid") has many fast unit tests and few e2e tests. The **trophy** (Kent C. Dodds: "write tests, not too many, mostly integration") emphasizes integration tests on top of static analysis. **Resolution:** shape tests to where your bugs are. Pure logic → unit; framework wiring → integration; critical journeys → a few e2e.

### 4.3 Test types
| Type | Purpose | Tools/notes |
|---|---|---|
| Unit | Logic in isolation | Don't mock what you own |
| Integration | Real DB/filesystem | Testcontainers; beware SQLite dialect differences |
| E2E | User journeys | Few; Playwright |
| Contract | API agreements | Pact; JSON/MCP schema checks |
| Property-based | Invariants over generated inputs | Hypothesis, fast-check, jqwik |
| Mutation | Suite quality | PIT, Stryker, mutmut |
| Fuzz | Malformed input | Jazzer, Atheris, OSS-Fuzz |
| Snapshot/golden | Large outputs | Review diffs; never blind-update |
| Load/perf | Capacity, latency | k6, Locust, JMH |

### 4.4 TDD and its evidence
Nagappan et al. (2008) studied three Microsoft teams and one IBM team. Pre-release defect density fell **40–90%** compared with similar non-TDD projects, while managers estimated **15–35%** more initial development time.\[13\] Controlled experiments are more mixed (Fucci et al., 2016: working in fine-grained, steady cycles mattered more than test-first order). **Takeaway:** test in small increments alongside code. Strict test-first is a valuable discipline for agents because it fixes the spec before the implementation can bias it.

### 4.5 Test design and anti-patterns
Test **behavior via public interfaces**. Tests that break on every refactor discourage simplification. Mock only at boundaries (network, clock, randomness), use fakes for your own code, and "don't mock what you don't own" (Freeman & Pryce, *GOOS*). Use Arrange–Act–Assert, one behavior per test, names like `rejectsExpiredToken`.
**Flakiness:** Google reported that about 1.5% of test runs were flaky, almost 16% of tests showed some flakiness, and 84% of pass→fail transitions involved flaky tests (Micco, 2016).\[14\]\[15\]\[16\]\[17\] Causes are sleeps, ordering, shared state, network, concurrency and unseeded randomness. Fix the cause or quarantine *with a ticket*, because flakes sometimes signal real races.\[16\]
Other anti-patterns: tests without assertions, tests that mirror implementation logic, giant fixtures, order dependence.

### 4.6 Coverage and its limits
Coverage shows what is *not* tested, not what is tested well. Mutation testing measures whether tests *detect* change. Google's system (Petrović et al., 2021) surfaces at most one mutant per changed, covered line during code review. Suppressing unproductive mutants raised developer-rated productive mutants from 15% to 89%.\[18\] **Practice:** mutation-test changed code in PRs, not whole codebases.

### 4.7 Nondeterministic and ML systems
Seed and log all RNGs. Use statistical assertions with tolerances. For ML: unit-test transforms and losses, run an "overfit a tiny batch" smoke test, check shapes and dtypes, detect train/serve skew, use perceptual-tolerance golden images for diffusion, and track fixed held-out evals over time. For LLM apps, use eval suites (§10.6).

### 4.8 Games and mods
Pull logic into pure classes (damage rolls, placement rules, curve math) with no Minecraft imports. Fabric docs: "There are two ways to automatically test your mod: unit tests with Fabric Loader JUnit or game tests with the Gametest framework from Minecraft," and client game tests are "similar to an end-to-end test."\[19\] NeoForge's GameTest API went from annotation-based to data-driven at 1.21.5.\[20\] Use seeded worldgen golden masters. In CI, boot a headless server for every (version × loader) jar.

**Checklist: Testing**
- [ ] Behavioral tests survive refactors; mocks only at boundaries
- [ ] No sleeps or order dependence; seeds fixed and logged
- [ ] Flaky tests tracked with owners
- [ ] Mutation testing on changed critical code; property tests for parsers and math
- [ ] Every supported platform/version boots in CI

---

## 5. Automation and Delivery

**CI/CD:** every push runs format → lint → types → tests → secret and dependency scans → artifact, ideally in under ~10 minutes. Build once and promote the same artifact. Every green main build is releasable.
**Build systems:** declarative, incremental, cached, hermetic (Gradle configuration and build cache, Bazel, Nx/Turborepo, uv). Commit wrappers and toolchain pins.
**Linters/formatters/types/static analysis:** Spotless, Prettier/Biome, Ruff, ktlint; Error Prone, ESLint, detekt, ShellCheck; TS `strict`, pyright/mypy strict, NullAway; CodeQL/Semgrep. **Ratchet:** fail on *new* violations and burn down old ones.
**Pre-commit hooks** (pre-commit, Husky/lint-staged, lefthook): fast (<5s) checks for format, staged lint and secrets. CI stays authoritative.
**Dependencies:** commit lockfiles (`pnpm-lock.yaml`, `uv.lock`, Gradle locking + `libs.versions.toml`), grouped Renovate/Dependabot PRs, Gradle dependency verification checksums, and review new deps like new code.
**Reproducible builds and releases:** pin toolchains (`.nvmrc`, `.python-version`, Gradle toolchains); tag-triggered CI releases; signed artifacts; generated changelogs; rollback-able.
**SemVer:** MAJOR breaking, MINOR features, PATCH fixes. Encode the platform in build metadata (e.g. `mymod-<version>+mc<version>-<loader>.jar`) and keep loader dependency ranges accurate.
**Feature flags** separate deploying from releasing, but each flag is a branch in the code. Give each an owner and an expiry, and delete it after rollout. Per the SEC's 2013 order (Release No. 34-70694), Knight Capital's new code "repurposed a flag that was formerly used to activate the Power Peg code," and Knight lost $460 million in about 45 minutes on Aug 1, 2012.
**Trunk-based development:** DORA defines it as "fewer than three active branches in a code repository; branches and forks having very short lifetimes (e.g., less than a day) before being merged into mainline," and links it to higher delivery performance. Hide incomplete work behind flags or branch-by-abstraction.
**Monorepo vs polyrepo / IaC:** for related mods, use one repo per product family with shared Gradle convention plugins. Make infrastructure declarative (Terraform, Ansible, Nix, Compose) so a rented GPU box can be recreated from a script.
**DORA / Accelerate:** Forsgren, Humble & Kim found throughput (deploy frequency, lead time) and stability (change failure rate, time to restore) *improve together*. They are not a tradeoff. The **2025 DORA report** found AI use near-universal (90%) and now positively associated with throughput, but "AI adoption does continue to have a negative relationship with software delivery stability."\[21\]\[22\] AI amplifies both strong and weak engineering systems.\[23\]

**Checklist: Delivery**
- [ ] One-command build from clean checkout; toolchains pinned
- [ ] CI: format, lint, types, tests, scans in <10 min
- [ ] Lockfiles committed; automated update PRs
- [ ] CI publishes releases from tags; changelog generated
- [ ] Flags have owners and expiry; branches live <1–2 days

---

## 6. Scaling, Performance and Reliability

**Performance:** profile before optimizing (async-profiler/JFR, Spark for Minecraft, Chrome DevTools, py-spy, PyTorch profiler). Fix algorithms and data layout before micro-tuning, use JMH for microbenchmarks, and report p50/p95/p99, not averages. In Minecraft the budget is the **50 ms tick**: avoid per-tick allocation, logic-triggered chunk loads and O(n²) entity scans.
**Caching:** Karlton: "There are only two hard things in Computer Science: cache invalidation and naming things." Define key, TTL, invalidation trigger, size bound and stampede protection, and measure hit rate.
**Databases:** index for actual query patterns and verify with `EXPLAIN`. Keep transactions short and never hold one open across network calls. Migrations are versioned and forward-only (Flyway, Alembic, Drizzle, `PRAGMA user_version`). Zero-downtime changes go through expand/contract: add nullable column → backfill → switch reads → constrain → drop. **Version every persisted format** (NBT, JSON, save files) and test loading old fixtures forever.
**Concurrency/async/queues:** structured concurrency (Kotlin coroutines, Java 21 virtual threads, `asyncio.TaskGroup`). Never block event loops or main threads. Queues need dead-lettering, idempotent consumers and depth alerts.
**Scaling:** vertical first, because it is simpler. Go horizontal for redundancy, which requires stateless services and externalized state. For GPU inference, batching and bigger GPUs usually beat more nodes.
**Backpressure, rate limits, retries, idempotency:** bounded queues that shed load when full; token buckets; respect upstream limits (Discord `429 retry_after`, LLM APIs); exponential backoff with jitter plus a retry budget; idempotency keys so retried sends or scanner re-runs don't double-apply.
**Observability:** structured logs with correlation IDs and no secrets; RED and USE metrics; OpenTelemetry traces; alert on user-felt symptoms, with a runbook for each alert.
**SRE** (Beyer et al., *Site Reliability Engineering*): SLIs, SLOs and **error budgets** (1 − SLO). A spent budget means reliability work comes before features. Incidents: assign roles, mitigate first. **Blameless postmortems** with owned action items.
**Teams:** Conway's Law, where systems mirror communication structures. Make ownership explicit.

**Checklist: Scaling/Reliability**
- [ ] Profiled before optimizing; hot-path benchmarks
- [ ] Caches bounded with invalidation rules
- [ ] Migrations and persisted formats versioned and tested
- [ ] Timeouts, jittered retries, idempotency keys
- [ ] Structured logs, key metrics, alerts with runbooks; SLOs for user-facing services

---

## 7. Code Review

### 7.1 What review actually does
Bacchelli & Bird (ICSE 2013, Microsoft) found that defect-finding is the top *motivation* but outcomes are "less about finding errors than expected." Review mainly delivers code improvement, knowledge transfer and awareness, and "context and change understanding is the key of any review."\[24\] Sadowski et al. (Google, ICSE-SEIP 2018, ~9M changes): **median change of 24 lines**, usually one reviewer, median review latency under 4 hours.\[25\]\[26\] Review works *because* changes are small.

### 7.2 Google's Code Review Developer Guide
Approve once a change "definitely improves the overall code health of the system," even if it isn't perfect. Review design, functionality, complexity (including over-engineering: solve "the problem they know needs to be solved now, not the problem that the developer speculates might need to be solved in the future"), tests, naming, comments, style and docs. Keep CLs small. Mark optional comments "Nit:".

### 7.3 Feedback
Critique code, not people, explain why, and label severity (`issue:`, `suggestion:`, `nit:`). Authors write the description (what, why, how tested, rollback) and self-review first.

### 7.4 Priority order
1 Correctness (edge cases, errors, concurrency, time, encoding) → 2 Security → 3 Design (right place? reuse? needless abstraction?) → 4 Tests (would they fail if the code were wrong?) → 5 Size and simplicity (dead code left behind?) → 6 Readability → 7 Performance where it matters → 8 Operability (logs, flags, migrations, rollback).

### 7.5 Size
Keep PRs small. The SmartBear/Cisco study (2006; 2,500 reviews, 3.2M LOC) advises: "Review fewer than 200-400 LOC at a time… 200 LOC is a good limit; 400 is the absolute maximum." Split refactor from behavior, stack dependent PRs, and isolate mechanical changes.

### 7.6 Reviewing AI-generated code
Treat it like code from a fast, well-read, overconfident contributor with no memory of your codebase. Verify every **package and API exists** at the pinned version. Look for **duplicated** existing helpers, **insecure defaults** (XSS, SQL), **scope creep** (unrequested refactors, reformatting, new config), and **weakened tests** (deleted assertions, skips, changed expected values). Require test output as evidence.

**Checklist: Review**
- [ ] Description: what/why/how-tested/rollback
- [ ] Small, single-purpose diff; refactors separated
- [ ] Edge and error paths tested; tests not weakened
- [ ] No unjustified new dependency; no secrets; authz server-side
- [ ] No duplication of existing utilities; no speculative generality

---

## 8. Auditing Existing Codebases

### 8.1 Process
Base every finding on evidence: *location, evidence, impact, fix, effort, risk*. Prefer findings that reduce code.
1. **Orient:** README, CLAUDE.md/AGENTS.md, build files, CI, changelog. Build and test from a clean checkout; whether that works is finding #1.
2. **Map the architecture:** modules, entry points (main, `fabric.mod.json` entrypoints, mixin configs, routes, bot commands, cron jobs), dependency graph (jdeps, dependency-cruiser, pydeps). Flag cycles and layering violations.
3. **Hotspots** (§8.2).
4. **Dependencies:** unused (knip, deptry, Gradle dependency-analysis plugin), outdated, vulnerable (OSV-Scanner, `npm audit`, `pip-audit`).
5. **Test health:** coverage on hotspots, flakes, runtime, assertion quality, a mutation sample.
6. **Build health:** time, reproducibility, warnings, number of build scripts per target (matrix sprawl), CI releases.
7. **Security:** secrets scan of full history, OWASP pass, trust boundaries (client packets, Discord input, web input, MCP tool args), CVEs.
8. **Quality scan:** dead code, duplication (PMD CPD, jscpd), complexity outliers.
9. **Docs and ops:** README accuracy, runbooks, logs.

### 8.2 Hotspot analysis (Tornhill, *Your Code as a Crime Scene*, *Software Design X-Rays*)
```bash
git log --since=1.year --format= --name-only | grep -v '^$' | sort | uniq -c | sort -rn | head -30
# Multiply change frequency by a complexity proxy (LOC, indentation depth) and rank.
```
Most of the cost sits in code that is both complex *and* frequently changed. Complex code nobody touches can wait. Also check **knowledge distribution** (author concentration, i.e., bus factor) and **temporal coupling** (files that change together without a code dependency).

### 8.3 Debt classification and prioritization
Fowler's **Technical Debt Quadrant** (reckless/prudent × deliberate/inadvertent) classifies origin. Type it as design, code, test, build, dependency, docs or infra debt. Cunningham: debt is fine if repaid, and the interest is the extra cost of every change, which is why hotspot debt matters most. **Prioritize** by impact against effort: quick wins first (delete dead code, drop unused deps, add CI), then planned big bets (split a god class in a hotspot), plus opportunistic Boy Scout fixes. Security criticals jump the queue.

### 8.4 Actionable recommendations
Bad: "Loot code quality is poor." Good: "`LootManager.java` (1,240 lines; changed in 38 of the last 50 commits) mixes persistence, rolling and events. Extract the pure `LootRoller` behind characterization tests capturing rolls for 200 seeded containers. Expected −300 LOC, unit-testable core. Effort M; risk low."

### 8.5 Report structure
1 Executive summary (top risks, quick wins, health) · 2 Scope and method (SHA, tools) · 3 Architecture map · 4 Hotspot table · 5 Findings (ID, severity, location, evidence, fix, effort, risk) · 6 Reduction opportunities with estimated LOC removed · 7 Test and build health · 8 Security · 9 Now/Next/Later roadmap of behavior-preserving, shippable steps · 10 Appendix of commands and raw metrics.

### 8.6 Rewrite or not
Spolsky ("Things You Should Never Do, Part I") calls the from-scratch rewrite "the single worst strategic mistake": old code embodies years of fixes. Prefer strangler fig, branch by abstraction and expand/contract. A rewrite is **justified** only when the platform is dead, the code is small, behavior is pinned by tests or a spec, or the domain fundamentally changed. Even then, run old and new in parallel and compare. For mods, rewrite one version-specific module at most, never the whole mod.

**Checklist: Audit**
- [ ] Clean-checkout build and tests recorded
- [ ] Architecture and dependency graph; cycles listed
- [ ] Top-10 hotspots with churn and complexity
- [ ] Dead code, duplication, unused deps quantified
- [ ] Full-history secrets scan; CVEs listed
- [ ] Findings have evidence, impact, fix, effort, risk; roadmap is incremental

---

## 9. Guidance for AI Coding Agents

### 9.1 Where AI-generated code fails
- **Duplication over reuse:** GitClear (2025; 211M changed lines, 2020–2024) found moved (refactored) lines fell from 25% of changes in 2021 to under 10% in 2024, and copy/pasted lines rose from 8.3% to 12.3%. GitClear also recorded "an 8-fold increase in the frequency of code blocks with 5+ duplicated lines during 2024," and two-week churn rose from 3.1% to 5.7%. This is correlational, not line-level attribution. The viral "40% of AI code reverted" figure is not in GitClear's reports.\[27\]\[28\]
- **Hallucinated packages:** Spracklen et al. (USENIX Security 2025): 576,000 samples, 16 LLMs, 19.7% of recommended packages nonexistent, 205,474 unique fake names (commercial models ~5%, open models ~21%). Repeats are predictable, which enables "slopsquatting."\[29\]\[30\]\[31\]
- **Security:** Veracode 2025 (100+ LLMs, 80 tasks): 45% of samples introduced OWASP Top 10 flaws, newer and bigger models were not more secure, Java fared worst (>70% failure), and XSS was handled poorly.\[32\]\[33\]\[34\]\[35\] Vendor study, curated tasks.
- **Perceived vs real speed:** METR RCT (July 2025; 16 experienced OSS developers, 246 tasks in their own repos): with AI allowed, tasks took **19% longer**, yet developers believed they were ~20% faster.\[36\]\[37\] One setting and early-2025 tools, but the lesson holds: measure, don't trust perception.
- **Code health amplifies errors:** CodeScene (2026 whitepaper, vendor) reports AI defect risk at least 60% higher in unhealthy code.\[38\]\[39\]
- Also: over-engineering, verbosity, outdated APIs (acute in Minecraft, where APIs change every version), editing tests to pass, claiming success without running anything, sweeping unrequested changes.

### 9.2 Benchmarks
On Feb 23, 2026, OpenAI stopped reporting SWE-bench Verified. In an audit of frequently failed tasks, at least 59.4% had flawed tests rejecting correct solutions, and frontier models could reproduce gold patches (contamination). OpenAI recommended SWE-bench Pro instead.\[40\]\[41\] **Lessons:** benchmark scores overstate real-world reliability, passing tests ≠ correct, and your repo's own tests and review are the benchmark that counts.

### 9.3 The agentic loop
Anthropic's "Claude Code: Best practices for agentic coding" recommends **Explore → Plan → Code → Commit** and a TDD loop: write tests from input/output pairs, "run the tests and confirm they fail," commit them, then write code "not to modify the tests" and iterate until green.\[42\]
1. **Read before editing.** Find existing utilities and conventions, and search before writing a helper.
2. **Plan:** files to touch and how to verify. Ask when requirements are ambiguous or the change is risky.
3. **Test first,** or write characterization tests for legacy code.
4. **Smallest diff** that does the job. No drive-by refactors or reformatting; propose those separately.
5. **Run it:** build, tests, lint, types, launch the app or server. Show output. Never assume.
6. **Self-review** against §7.6: duplication, leftovers, weakened tests, secrets, hallucinated imports.
7. **Commit small, reversible steps,** with refactor and behavior commits kept separate.
8. **Report honestly:** what was done, how it was verified, what wasn't verified, risks.

### 9.4 Rules for agents
Prefer deletion and reuse over addition, and remove what your change made obsolete. Verify every API and package against the pinned version's docs or source, never memory. Never weaken tests unless they're provably wrong, and say so if you change one. Stay in scope: list other issues, don't silently fix them. Stop and ask before destructive operations (data deletion, force-push, migrations), on security-sensitive changes, or after two failures of the same kind. Manage context: targeted search and reads, plans as summaries, subagents for independent investigation, clear context between unrelated tasks.

### 9.5 CLAUDE.md / AGENTS.md
Anthropic recommends documenting commands, code style, testing instructions, repo etiquette and quirks, and tuning these files like prompts.\[43\]\[44\] Anthropic's Claude Code memory docs say to "target under 200 lines per CLAUDE.md file," because "Files over 200 lines consume more context and may reduce adherence." Practitioners also add a rule whenever the agent makes a mistake worth preventing, and nest per-directory files in monorepos. Include: commands that work on the first try; a 10-line architecture map; conventions that differ from defaults; "never" rules (no `@Overwrite`, no committed secrets); how to verify (which GameTests, server boot); release steps.

### 9.6 Human supervision
Set acceptance criteria and ask for a plan first. Require evidence (test output, logs). Review with §7.6. Reject sprawling diffs. Measure outcomes (defects, churn, reverts), not felt speed. Grant least privilege and sandbox execution and network egress.

**Checklist: Agent change**
- [ ] Read relevant code; searched for existing helpers
- [ ] Plan stated; scope limited to the request
- [ ] Tests written/run with output shown
- [ ] Imports and APIs verified at pinned versions
- [ ] No weakened tests or unrequested refactors; obsolete code removed
- [ ] Honest summary including what's unverified

---

## 10. Ecosystem-Specific Sections (extensible)

### 10.1 Java, Gradle, Minecraft (Fabric / NeoForge / Mixins)
**Idioms (Java 21+):** records; sealed interfaces + pattern `switch`; `Optional` only as a return type; immutable collections; try-with-resources; `java.time`; explicit `StandardCharsets.UTF_8`.
**Gradle:** Kotlin DSL; version catalogs; **convention plugins** in `build-logic/` instead of copy-pasted scripts; configuration cache; toolchains; committed wrapper.
**Multi-loader:** a loader-agnostic **common** module of pure logic, plus thin fabric/neoforge modules behind a small `Platform` interface (MultiLoader-Template/Architectury style).\[45\]
**Multi-version:** **Stonecutter** gives "one source tree, one Gradle project per Minecraft version," with version differences in comment conditions. Stonecraft claims to replace "about 500 lines of copy-paste build.gradle.kts" with one line.\[46\]\[47\] For 13+11-jar matrices this is the biggest consolidation lever. Keep conditional blocks tiny, extract a version shim when they pile up, and retire old versions deliberately.
**Loom/MDG:** Fabric Loom's `include` "Declares a dependency that should be included as a jar-in-jar in the final mod output". It is non-transitive and attached to `remapJar`/`jar`, so shadowJar won't pick it up. Plugin IDs: `net.fabricmc.fabric-loom` (26.1+, unobfuscated) and `net.fabricmc.fabric-loom-remap` (≤1.21.11). ModDevGradle uses `jarJar`. Jar-in-Jar "is a negotiation system," so declare `strictly`/`prefer` ranges.\[48\]\[49\]
**Mixins:** the Fabric Wiki: "@Overwrite should almost *never* be used". @Redirect/@ModifyConstant "cannot chain". Prefer MixinExtras `@WrapOperation`/`@ModifyExpressionValue`, which chain. Prefix added members with the modid and mark them `@Unique`.\[50\]\[51\]\[52\] Keep mixin bodies one-line delegations to testable classes. Use the narrowest injection point, and let broken targets fail loudly at load.
**Server-side mods:** never trust client packets; version persisted data with migration tests; keep worldgen deterministic per seed.
**Publishing:** Modrinth's official **Minotaur** (`com.modrinth.minotaur`), or **mod-publish-plugin** (`me.modmuss50.mod-publish-plugin`; CurseForge, Modrinth, GitHub, Discord; dry-run; one `publishMods` task).\[53\]\[54\]\[55\] Publish from CI on tag.
**Testing:** JUnit for pure logic; Fabric server and client GameTests (`src/gametest/java`, `fabric-gametest` entrypoint); NeoForge GameTest (data-driven from 1.21.5); a server-boot smoke test per jar.\[19\]\[56\]\[57\]
**Pitfalls:** client classes reachable from server code; off-thread world access; per-tick allocation; registry access before registration; assuming names or mappings persist across versions.
**Review checklist:** no @Overwrite/@Redirect without written justification · thin mixins · no client classes on server paths · jar-in-jar ranges declared · persisted data versioned · matrix green.

### 10.2 TypeScript / JavaScript
**Idioms:** `strict` + `noUncheckedIndexedAccess`; discriminated unions; runtime schema validation (Zod/Valibot), because types vanish at runtime; every promise awaited or handled; ESM.
**Tooling:** pnpm/npm lockfile; typescript-eslint or Biome; Prettier; Vitest; Playwright; knip.
**Pitfalls:** dependency bloat; `==` coercion; Date/timezone bugs; XSS via `innerHTML`; secrets in client bundles (shipped means public); memory growth in long-running bots.
**Self-contained HTML tools:** no dependencies, or vendored files pinned with SRI; no inline secrets; extract logic into a testable module.
**Discord bots:** handle reconnect and resume; respect rate-limit buckets; acknowledge interactions within 3 s and defer longer work; authorize every command; never log tokens.
**Review checklist:** no `any` leaks · boundary validation · no floating promises · no client secrets.

### 10.3 Python
**Idioms:** type hints checked by pyright/mypy; dataclasses/pydantic; `pathlib`; context managers; `logging`.
**Packaging/tooling:** `pyproject.toml`; **uv** with `uv.lock` (or Poetry); pinned Python; Ruff; pytest; Hypothesis; pip-audit.
**ML pipelines:** config-driven runs (Hydra/YAML) saved with checkpoints; seed everything; log metrics and artifacts (W&B/MLflow); version datasets by hash or DVC; record git SHA and lockfile per run; checkpoint and resume, since rented GPUs get preempted; validate shapes early.
**Notebooks → production:** explore in notebooks, move logic into tested modules, strip outputs (nbstripout).
**Pitfalls:** mutable default args; late-binding closures; `pickle`/`torch.load` on untrusted files (use `weights_only=True`, safetensors); silent dtype and device mismatches.
**Review checklist:** typed and checked · locked · seeds and configs logged · no untrusted pickle.

### 10.4 Android / Kotlin
**Idioms:** null-safety; `val`/data classes; sealed UI state; structured coroutines (`viewModelScope`); Flow; Compose with unidirectional data flow. **Tooling:** Android Lint, detekt, R8. **Pitfalls:** main-thread I/O (ANRs); leaked Activity context; over-broad permissions; secrets in the APK. **Testing:** JUnit + Turbine, Robolectric, Compose UI tests. **Review checklist:** no main-thread I/O · lifecycle-aware collection · minimal permissions.

### 10.5 Embedded / microcontrollers
**Idioms:** static allocation; non-blocking loops or an RTOS; debounced inputs; watchdog on; **safe default state on boot and fault** (a smart switch's relay must default safe).
**Tooling:** PlatformIO/ESP-IDF with pinned frameworks; warnings as errors.
**Pitfalls:** blocking `delay()` starving Wi-Fi; heavy ISRs (set a flag, handle it in the loop); missing `volatile`; `millis()` overflow (compare by subtraction); hardcoded credentials; unauthenticated control endpoints; unsigned OTA; mains safety (certified relay modules, isolation).
**Testing:** host-side unit tests; hardware-in-the-loop; soak tests.
**Review checklist:** watchdog · safe defaults · no secrets in source · authenticated control and OTA.

### 10.6 LLM / AI applications (prompts, evals, MCP, inference)
**Prompts are code:** version and review them, delimit untrusted data, use structured outputs validated against a schema.
**Evals:** build sets from real failures. Use exact, programmatic and rubric (LLM-judge calibrated against human labels) checks. Run in CI on prompt or model changes. Track cost and latency.
**MCP servers:** the protocol can't enforce safety, so hosts and servers must. The OWASP MCP Security Cheat Sheet: "Treat the *entire* tool schema as a potential injection surface"; validate all tool inputs (they come from LLM output shaped by possibly malicious context); sanitize outputs; least privilege per tool; sandbox local servers; no shared tokens; guard URL-fetching tools against SSRF.\[58\]\[59\] Never pair an untrusted-content reader with an unapproved exfiltration path.\[58\] Pin and diff tool descriptions to catch rug pulls.\[60\]
**vLLM on rented GPUs:** pin model revision, vLLM version and CUDA image; set `--max-model-len` and GPU memory utilization deliberately; monitor tokens/s, queue depth, TTFT and p95; health checks with auto-restart; expose only via Tailscale or an authenticated proxy.
**Pitfalls:** injection via retrieved content; unbounded token spend; nondeterministic tests; leaking prompts or secrets through tool output.
**Review checklist:** prompts versioned with evals · schema-validated outputs · least-privilege tools · authenticated endpoints · cost caps.

### 10.7 SQL / SQLite
Parameterized queries; explicit columns; schema constraints; `PRAGMA user_version` migrations. **SQLite:** `PRAGMA foreign_keys=ON` (off by default, per connection); WAL mode; `busy_timeout`; batch writes in transactions (orders of magnitude faster); `STRICT` tables, since the default is type affinity; back up via `.backup`/`VACUUM INTO`. **Scheduled scanners:** idempotent UPSERTs (`ON CONFLICT`); run start and finish records; unique constraints for dedupe; a lock against overlapping runs; cursors updated in the same transaction as the work.

### 10.8 Shell and infrastructure
`set -euo pipefail`; quote variables; ShellCheck in CI; `mktemp` + `trap` cleanup; move long scripts to Python. Pin images by digest; non-root containers; least-privilege Tailscale ACLs; backups proven by restoring them.

### 10.9 Template for new ecosystems
`### 10.N <Name>` → **Idioms** (with why) → **Tooling** (build, format, lint, types, test, security) → **Pitfalls** → **Testing** → **Review checklist** (5–8 items). Link to the language-agnostic sections rather than repeating them.

---

## 11. Engineering Process and Judgment

**Specs:** PRDs (problem, users, goals, **non-goals**, metrics); design docs (context, proposal, alternatives, tradeoffs, rollout and rollback, test plan), reviewed before code because paper is cheapest; **ADRs** (Nygard: context → decision → consequences, kept in the repo and superseded, never edited) answer "why is it like this?" for humans and agents.
**Estimation:** split work into pieces of a day or less, give ranges, and calibrate against past actuals. Brooks's Law: adding people to a late project makes it later. Cut scope, not quality.
**Tech debt:** visible register with interest estimates, paid down where interest is highest (hotspots), steady capacity rather than "refactor sprints", CI ratchets to prevent new debt.
**Maintainability and open source:** "Choose Boring Technology" (McKinley); few dependencies; automated upgrades; README with a compatibility table, LICENSE, changelog, SemVer, license compliance for bundled libraries (e.g., Polymer's LGPL).
**Heuristics:** "Make it work, make it right, make it fast" (Beck). Gall's Law: working complex systems evolve from working simple ones. Chesterton's Fence: learn why it's there, then remove it if the reason is gone. Make reversible decisions fast and irreversible ones slowly. The best code is no code.

---

## 12. Canonical Reading List

**Design:** Ousterhout, *A Philosophy of Software Design*; Fowler, *Refactoring*; Feathers, *Working Effectively with Legacy Code*; Hunt & Thomas, *The Pragmatic Programmer*; Metz, *99 Bottles of OOP*; Beck, *Tidy First?*; Brooks, *The Mythical Man-Month*; Bloch, *Effective Java*.
**Testing:** Beck, *TDD: By Example*; Freeman & Pryce, *GOOS*; Khorikov, *Unit Testing*.
**Delivery/operations:** *Accelerate*; *Continuous Delivery*; *Site Reliability Engineering*; *Software Engineering at Google*; Kleppmann, *Designing Data-Intensive Applications*.
**Codebase analysis:** Tornhill, *Your Code as a Crime Scene*, *Software Design X-Rays*.
**Ecosystem docs:** Fabric Docs and Wiki, NeoForged docs, MixinExtras wiki, Stonecutter, Minotaur, mod-publish-plugin.

---

## 13. Caveats

- Empirical software engineering evidence is thinner than folklore suggests. Several key figures come from single studies (METR, Nagappan) or vendors (GitClear, Veracode, CodeScene), so treat them as directional.
- AI-tooling results from 2024–2025 date quickly. Re-measure in your own context.
- Minecraft toolchains shift every version (Loom plugin IDs, NeoForge GameTest API, mappings). Check version-specific docs.
- Numeric thresholds here are conversation starters, not rules to enforce mechanically.

## Sources

1. [The Wrong Abstraction — Sandi Metz](https://sandimetz.com/blog/2016/1/20/the-wrong-abstraction)
2. [A little copy-paste is cheaper than the wrong abstraction - DEV Community](https://dev.to/adioof/a-little-copy-paste-is-cheaper-than-the-wrong-abstraction-1b9l)
3. [OWASP Top 10 2025](https://cybersecuritynews.com/owasp-top-10-2025/)
4. [OWASP Top 10:2025 Cheat Sheet - Free One-Pager](https://cybersecurity101.net/cheatsheets/owasp-top-10/)
5. [Code Red: The Business Impact of Code Quality– A Quantitative Study of 39 Proprietary Production Codebases](https://arxiv.org/pdf/2203.04374)
6. [GitHub - empear-analytics/code-health-study-tech-debt-2022: A complete replication package for our research paper for TechDebt 2022 · GitHub](https://github.com/empear-analytics/code-health-study-tech-debt-2022)
7. [\[PDF\] Code Red: The Business Impact of Code Quality - A Quantitative Study of 39 Proprietary Production Codebases](https://www.semanticscholar.org/paper/0fc0699c9c0e6ce1ee92ef61c892e0726324d1d7)
8. [of 1 14 Code Red: The business impact of low code quality Whitepaper](https://codescene.com/hubfs/web_docs/Business-impact-of-code-quality.pdf)
9. [The Cost of Abstraction](https://snormore.dev/blog/the-cost-of-abstraction/)
10. [OWASP Top 10:2025 Explained: Categories, Changes and Examples](https://wz-it.com/en/knowledge/security/owasp-top-10-2025-explained/)
11. [OWASP Top 10 2025: Full List, Code Examples & Fixes](https://nurbak.com/en/blog/owasp-top-10-2025/)
12. [OWASP Top 10 2025: Full List & Changes from 2021](https://bsg.tech/blog/owasp-top-10/)
13. [Realizing quality improvement through test driven development: results and](https://www.microsoft.com/en-us/research/wp-content/uploads/2009/10/Realizing-Quality-Improvement-Through-Test-Driven-Development-Results-and-Experiences-of-Four-Industrial-Teams-nagappan_tdd.pdf)
14. [Flaky Test Statistics 2026: Prevalence & Cost](https://qualflare.com/blog/flaky-test-statistics/)
15. [The State of Continuous Integration Testing @Google](https://static.googleusercontent.com/media/research.google.com/en//pubs/archive/45880.pdf)
16. [Flaky Tests: How to Detect, Quarantine and Fix Them](https://playerzero.ai/resources/flaky-tests-detection-and-quarantine)
17. [The Economics of Flaky Tests: What They Really Cost a Team - Java Code Geeks](https://www.javacodegeeks.com/2026/10/the-economics-of-flaky-tests-what-they-really-cost-a-team.html)
18. [Practical Mutation Testing at Scale A view from Google](https://arxiv.org/html/2102.11378v2)
19. [Automated Testing](https://docs.fabricmc.net/develop/automatic-testing)
20. [Align version guidance with Minecraft 1.21.11, 26.1.2 and 26.3 · Issue #40 · julian-perge/minecraft-agent-skills · GitHub](https://github.com/julian-perge/minecraft-agent-skills/issues/40)
21. [Announcing the 2025 DORA Report](https://cloud.google.com/blog/products/ai-machine-learning/announcing-the-2025-dora-report)
22. [2025 DORA Report: State of AI-assisted Software Development](https://businessdatasolutions.github.io/ai-wiki/sources/2025-09-23-dora-2025-state-of-ai-assisted-software-development)
23. [DORA 2025: AI Amplifies Your Strengths (and Your Weaknesses)](https://lcmh.fr/en/articles/2026/dora-2025-ai-amplifier-software-development/)
24. [Zurich Open Repository and Archive University of Zurich University Library](https://www.zora.uzh.ch/server/api/core/bitstreams/9d246a0d-fb01-495a-a493-3e2e78e73aed/content)
25. [Modern Code Review: A Case Study at Google Presented by Youssef Souati 10/8/25](https://plg.uwaterloo.ca/~migod/846/current/summaries/10-Youssef-GoogleCodeReview-slides.pdf)
26. [All leap, no look - by Jeffry Babb - Sprint and Drift](https://sprintanddrift.substack.com/p/all-leap-no-look)
27. [GitClear data suggests AI coding assistants are pushing...](https://vibegraveyard.ai/story/gitclear-ai-copilot-code-quality-study/)
28. [GitClear never published the “40% of AI code is reverted” stat · Mike Biggerstaff](https://www.mikebiggerstaff.me/writing/gitclear-40-percent)
29. [Slopsquatting: Your AI Invented a Package, and an Attacker Was Waiting - DEV Community](https://dev.to/james_anderson_h/slopsquatting-your-ai-invented-a-package-and-an-attacker-was-waiting-1g67)
30. [Package Hallucinations: How LLMs Can Invent Vulnerabilities](https://www.usenix.org/publications/loginonline/we-have-package-you-comprehensive-analysis-package-hallucinations-code)
31. [Slopsquatting meets Dependency Confusion](https://nesbitt.io/2025/12/10/slopsquatting-meets-dependency-confusion.html)
32. [Veracode October 2025 Update: GenAI Code Security Report |](https://www.veracode.com/resources/analyst-reports/2025-genai-code-security-report/)
33. [AI-generated code poses major security risks in nearly half of all development tasks, Veracode research reveals - SD Times](https://sdtimes.com/security/ai-generated-code-poses-major-security-risks-in-nearly-half-of-all-development-tasks-veracode-research-reveals/)
34. [Who is responsible for AI-generated code: a review of the Veracode 2025 report](https://softprom.com/who-is-responsible-for-ai-generated-code-a-review-of-the-veracode-2025-report)
35. [AI-Generated Code Security Risks - Why Vulnerabilities Increase 2.74x and How to Prevent Them - SoftwareSeni](https://www.softwareseni.com/ai-generated-code-security-risks-why-vulnerabilities-increase-2-74x-and-how-to-prevent-them/)
36. [Experienced developers were 19 percent slower with AI tools in a METR trial - ScienceBlog.com](https://scienceblog.com/randomized-trial-metr-found-experienced-developers-completed-real/)
37. [METR study finds experienced developers were 19% slower...](https://vibegraveyard.ai/story/metr-ai-slows-experienced-developers-study/)
38. [January 7, 2026 (Version 2, March 5, 2026) AI-Ready Code: How Code Health](https://codescene.com/hubfs/whitepapers/AI-Ready-Code-How-Code-Health-Determines-AI-Performance.pdf)
39. [1 2026 AI Playbook Objective CodeHealth™ Guidance for Safe, Scalable AI Coding](https://codescene.com/hubfs/CodeScene-AI-Playbook-2026.pdf)
40. [Beyond Passing Tests: A Systematic Review and Controlled Re-evaluation of Techniques for Improving the Quality of LLM-Generated Code](https://arxiv.org/pdf/2610.38977)
41. [OpenAI Retires SWE-bench Verified: 59% of Audited Tasks Have Broken Tests, Frontier Models All Saw the Answers](https://stackfutures.com/blog/openai-retires-swe-bench-verified/)
42. [Claude Code: Best practices for agentic coding](https://www.anthropic.com/research/claude-code-best-practices)
43. [Claude Code Best Practices for Agentic Coding: Lessons from a Preferred Services Partner](https://www.zartis.com/claude-code-best-practices-agentic-coding)
44. [Engineering at Anthropic](https://www.anthropic.com/engineering/claude-code-best-practices)
45. [GitHub - rotgruengelb/stonecutter-mod-template: Stonecutter Multi-Loader & Multi-Version Minecraft Mod Template · GitHub](https://github.com/rotgruengelb/stonecutter-mod-template)
46. [GitHub - OddHero/minecraft-mod-template: Architectury multi-loader Minecraft mod template: one Stonecutter source tree for Minecraft 1.21 to 26.3 on Fabric and NeoForge · GitHub](https://github.com/OddHero/minecraft-mod-template)
47. [GitHub - meza/Stonecraft: A minecraft multi-version, multi-loader mod development gradle plugin to help wire up Stonecutter and Architectury · GitHub](https://github.com/meza/Stonecraft)
48. [Jar-in-Jar](https://docs.neoforged.net/toolchain/docs/dependencies/jarinjar/)
49. [Loom](https://docs.fabricmc.net/develop/loom/)
50. [Modding Tips \[Fabric Wiki\]](https://wiki.fabricmc.net/tutorial:modding_tips)
51. [ModifyExpressionValue · LlamaLad7/MixinExtras Wiki · GitHub](https://github.com/LlamaLad7/MixinExtras/wiki/ModifyExpressionValue)
52. [Mixin: choosing the right tool (DRAFT) \[Fabric Wiki\]](https://wiki.fabricmc.net/tutorial:mixin_choosing_the_right_mixin)
53. [GitHub - modmuss50/mod-publish-plugin: A Gradle plugin to publish mods to a range of destinations · GitHub](https://github.com/modmuss50/mod-publish-plugin)
54. [Mod Publish Plugin](https://modmuss50.github.io/mod-publish-plugin/)
55. [Gradle - Plugin: com.modrinth.minotaur](https://plugins.gradle.org/plugin/com.modrinth.minotaur)
56. [fabric-docs/versions/1.21.8/develop/automatic-testing.md at main · FabricMC/fabric-docs · GitHub](https://github.com/FabricMC/fabric-docs/blob/main/versions/1.21.8/develop/automatic-testing.md)
57. [1.21.4 -\> 1.21.5](https://docs.neoforged.net/primer/docs/1.21.5/)
58. [MCP Security Risks and Best Practices (2026-07-28 Spec)](https://restfulapi.net/mcp-security/)
59. [MCP (Model Context Protocol) Security Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/MCP_Security_Cheat_Sheet.html)
60. [MCP Security Best Practices: A Practical Guide for 2026](https://blog.mcpservers.org/posts/mcp-security-best-practices)
