# Testing

Contents: why · shape of the suite · test types · TDD evidence · design and anti-patterns · flakiness · coverage vs mutation · nondeterministic and ML systems · games and plugins · checklist

## Why
Tests are an executable spec, the safety net that makes deletion safe, and design feedback (hard to test usually means badly coupled). For agents they are the external oracle that keeps working however full the context gets.

## Shape: pyramid, trophy, honeycomb
Pyramid (Cohn; Fowler): many fast unit tests, few e2e. Trophy (Dodds: "write tests, not too many, mostly integration") leans on integration plus static analysis. Resolve it by where your bugs are: pure logic → unit; framework wiring and I/O → integration; critical journeys → a few e2e.

## Test types
| Type | Purpose | Tools / notes |
|---|---|---|
| Unit | Logic in isolation | Don't mock what you own |
| Integration | Real DB, filesystem, queues | Testcontainers; SQLite is not your production SQL dialect |
| E2E | User journeys | Few; Playwright |
| Contract | API agreements | Pact; JSON/MCP schema checks |
| Property-based | Invariants over generated inputs | Hypothesis, fast-check, jqwik; parsers, math, serializers |
| Mutation | Suite quality | PIT, Stryker, mutmut |
| Fuzz | Malformed input | Jazzer, Atheris, OSS-Fuzz |
| Snapshot / golden | Large outputs | Review diffs; never blind-update |
| Load / perf | Capacity, latency | k6, Locust, JMH |

## TDD evidence
Nagappan et al. (2008; 3 Microsoft teams, 1 IBM): pre-release defect density fell 40–90% against similar non-TDD projects, for an estimated 15–35% more initial time. Controlled experiments are mixed; Fucci et al. (2016) found fine-grained steady cycles mattered more than test-first order. Takeaway: test in small increments alongside code. For agents, test-first is valuable because it fixes the spec before the implementation can bias it: write tests from input/output pairs, run them and confirm they fail, commit them, then implement without modifying them.

## Design and anti-patterns
- Test behavior through public interfaces. Tests that break on every refactor discourage simplification.
- Mock only at boundaries (network, clock, randomness, third-party APIs). Use fakes for your own code. "Don't mock what you don't own" (Freeman & Pryce): wrap it and test the wrapper with integration tests.
- Arrange–Act–Assert, one behavior per test, names like `rejectsExpiredToken`.
- Anti-patterns: no assertions; tests that mirror the implementation's logic; giant shared fixtures; order dependence; sleeps; asserting on log text.

## Flakiness
Google reported ~1.5% of test runs flaky, ~16% of tests with some flakiness, and 84% of pass→fail transitions involving a flaky test (Micco, 2016). Causes: sleeps, ordering, shared state, network, concurrency, unseeded randomness, time zones. Fix the cause, or quarantine with an owner and a ticket; a flake is sometimes a real race.

## Coverage vs mutation
Coverage shows what is not tested, not what is tested well. Mutation testing measures whether tests detect change. Google surfaces at most one mutant per changed, covered line in review; suppressing unproductive mutants raised developer-rated useful mutants from 15% to 89% (Petrović et al., 2021). Practice: mutation-test changed code in PRs, not whole codebases.

## Nondeterministic and ML systems
Seed and log every RNG. Use statistical assertions with tolerances. ML: unit-test transforms and losses; "overfit one tiny batch" smoke test; check shapes and dtypes early; detect train/serve skew; perceptual-tolerance golden images for generative models; fixed held-out evals tracked over time. LLM apps: eval suites built from real failures, run in CI on prompt or model change (see `references/ecosystems.md`, LLM section).

## Games, mods and plugins
Pull logic into pure classes with no engine imports (rolls, rules, curve math) and unit-test those. Use the engine's own test harness for wiring (e.g. game tests), seeded golden masters for generation, and boot every shipped artifact (each platform × version) headless in CI. For Minecraft-specific harnesses, use minecraft-mod-expert if installed.

## Checklist: testing
- [ ] Behavioral tests survive refactors; mocks only at boundaries
- [ ] No sleeps or order dependence; seeds fixed and logged
- [ ] Flaky tests tracked with owners
- [ ] Mutation testing on changed critical code; property tests for parsers and math
- [ ] Every supported platform/version boots in CI
