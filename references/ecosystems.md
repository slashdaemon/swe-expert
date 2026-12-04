# Ecosystem idioms and pitfalls

Contents: Java and Gradle · TypeScript/JavaScript · Python and ML · Kotlin/Android · Embedded · LLM apps and inference · SQL/SQLite · Shell and infrastructure · Template for a new ecosystem

Read only the section for the stack in hand. Language-agnostic rules live in the other references.

## Java and Gradle
**Idioms (Java 21+)**: records; sealed interfaces with pattern `switch`; `Optional` only as a return type; immutable collections; try-with-resources; `java.time`; explicit `StandardCharsets.UTF_8`.
**Gradle**: Kotlin DSL; version catalogs (`libs.versions.toml`); convention plugins in `build-logic/` instead of copy-pasted scripts; configuration cache; toolchains; committed wrapper; dependency locking and verification.
**Multi-platform products**: a platform-agnostic common module of pure logic, thin per-platform modules behind a small interface; one source tree with small conditional shims rather than per-version copies. Retire old targets deliberately.
**Pitfalls**: client/UI classes reachable from server code paths; off-thread access to thread-confined state; per-tick/per-frame allocation; reflection-based frameworks hiding call sites from dead-code tools.
**Testing**: JUnit 5 for pure logic, Testcontainers for integration, JMH for microbenchmarks, PIT for mutation.
**Minecraft mods** (Loom, ModDevGradle, Mixins, jar-in-jar, GameTest, per-version publishing): use minecraft-mod-expert if installed; don't answer those from this file.
**Review**: no client classes on server paths · thin glue over testable logic · persisted data versioned · every target built and booted in CI.

## TypeScript / JavaScript
**Idioms**: `strict` + `noUncheckedIndexedAccess`; discriminated unions; runtime schema validation (Zod/Valibot) because types vanish at runtime; every promise awaited or handled; ESM.
**Tooling**: pnpm/npm lockfile; typescript-eslint or Biome; Prettier; Vitest; Playwright; knip for dead code and unused deps.
**Pitfalls**: dependency bloat; `==` coercion; Date and time-zone bugs; XSS via `innerHTML`; secrets in client bundles (shipped means public); memory growth in long-running processes.
**Self-contained HTML tools**: no dependencies, or vendored and pinned with SRI; no inline secrets; logic in a testable module.
**Chat bots (Discord etc.)**: handle reconnect/resume; respect rate-limit buckets; acknowledge interactions within the platform deadline (Discord: 3 s) and defer longer work; authorize every command; never log tokens.
**Review**: no `any` leaks · boundary validation · no floating promises · no client secrets.

## Python and ML
**Idioms**: type hints checked by pyright/mypy; dataclasses/pydantic; `pathlib`; context managers; `logging` not print.
**Tooling**: `pyproject.toml`; uv with `uv.lock` (or Poetry); pinned Python; Ruff; pytest; Hypothesis; pip-audit; deptry/vulture for unused code.
**ML pipelines**: config-driven runs (Hydra/YAML) saved with checkpoints; seed everything; log metrics and artifacts (W&B/MLflow); version datasets by hash or DVC; record git SHA and lockfile per run; checkpoint and resume because rented GPUs get preempted; validate shapes early.
**Notebooks**: explore there, move logic into tested modules, strip outputs (nbstripout).
**Pitfalls**: mutable default args; late-binding closures; `pickle`/`torch.load` on untrusted files (use `weights_only=True`, safetensors); silent dtype and device mismatches.
**Review**: typed and checked · locked · seeds and configs logged · no untrusted pickle.

## Kotlin / Android
**Idioms**: null-safety; `val` and data classes; sealed UI state; structured coroutines (`viewModelScope`); Flow; Compose with unidirectional data flow.
**Tooling**: Android Lint, detekt, R8. **Testing**: JUnit + Turbine, Robolectric, Compose UI tests.
**Pitfalls**: main-thread I/O (ANRs); leaked Activity context; over-broad permissions; secrets in the APK.
**Review**: no main-thread I/O · lifecycle-aware collection · minimal permissions.

## Embedded / microcontrollers
**Idioms**: static allocation; non-blocking loops or an RTOS; debounced inputs; watchdog on; safe default state on boot and on fault (a relay defaults to the safe position).
**Tooling**: PlatformIO/ESP-IDF with pinned frameworks; warnings as errors. **Testing**: host-side unit tests, hardware-in-the-loop, soak tests.
**Pitfalls**: blocking `delay()` starving Wi-Fi; heavy ISRs (set a flag, handle it in the loop); missing `volatile`; `millis()` overflow (compare by subtraction); hardcoded credentials; unauthenticated control endpoints; unsigned OTA; mains wiring without certified, isolated modules.
**Review**: watchdog · safe defaults · no secrets in source · authenticated control and OTA.

## LLM apps and inference
**Prompts are code**: versioned, reviewed, untrusted data delimited, structured outputs validated against a schema.
**Evals**: build sets from real failures; exact, programmatic and rubric checks (LLM judge calibrated against human labels); run in CI on prompt or model change; track cost and latency.
**Self-hosted inference (e.g. vLLM)**: pin model revision, server version and CUDA image; set max context length and GPU memory utilization deliberately; monitor tokens/s, queue depth, TTFT and p95; health checks with auto-restart; expose only behind a private network or authenticated proxy.
**Pitfalls**: injection via retrieved content; unbounded token spend; nondeterministic tests; prompts or secrets leaking through tool output. MCP and tool security: `references/security.md`.
**Review**: prompts versioned with evals · schema-validated outputs · least-privilege tools · authenticated endpoints · cost caps.

## SQL / SQLite
Parameterized queries; explicit column lists; constraints in the schema; `PRAGMA user_version` migrations.
**SQLite**: `PRAGMA foreign_keys=ON` (off by default, per connection); WAL mode; `busy_timeout`; batch writes in one transaction (orders of magnitude faster); `STRICT` tables (the default is type affinity); back up with `.backup` or `VACUUM INTO`, never a file copy of a live DB.
**Scheduled jobs and scanners**: idempotent UPSERTs (`ON CONFLICT`); run start/finish records; unique constraints for dedupe; a lock against overlapping runs; cursors updated in the same transaction as the work.

## Shell and infrastructure
`set -euo pipefail`; quote every variable; ShellCheck in CI; `mktemp` + `trap` cleanup; move scripts past ~100 lines to Python. Pin container images by digest; run containers as non-root; least-privilege network ACLs; infrastructure declarative (Terraform, Ansible, Nix, Compose) so a machine can be recreated from a script; backups proven by restoring them.

## Template for a new ecosystem
`## <Name>` → **Idioms** (with why) → **Tooling** (build, format, lint, types, test, security) → **Pitfalls** → **Testing** → **Review** (5–8 items). Link to the language-agnostic references instead of repeating them.
