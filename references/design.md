# Design principles and correctness traps

Contents: complexity · modules and abstraction · principles and misapplications · state and errors · APIs and data · smells · concurrency · correctness traps · premature work · distributed calls · config drift · checklists

## Complexity
Complexity is anything in a system's structure "that makes it hard to understand and modify" (Ousterhout); it shows up as change amplification, cognitive load and unknown unknowns. Drive accidental complexity toward zero (Brooks). Simple = not intertwined; easy = familiar (Hickey). Write for a reader arriving cold, including an agent with a limited context: one level of abstraction per function, guard clauses over nesting, formatter-enforced style.

## Modules and abstraction
- Things that change together live together; decompose around design decisions likely to change (Parnas, information hiding).
- **Deep modules** hide much behind a small interface. **Shallow modules** (pass-through wrappers, one-method classes) add interface cost and hide nothing (Ousterhout).
- An abstraction is a bet on future variation. State its contract in one sentence with no "and also". Passing flags and adding conditional paths through shared code means the abstraction is wrong (Metz): see `references/reduction.md`.
- Single-implementation interfaces with no test seam are ceremony. Boolean flag parameters mean split the function.
- Name by domain role (`overdueInvoices`, not `list2`), length proportional to scope; avoid Manager/Helper/Util/Data. If you can't name it, its responsibility is unclear.
- Comments explain why (intent, constraints, rejected alternatives), never what. Write the interface comment first; if it's hard to write, the design is wrong.

## Principles and their misapplications
| Principle | Real meaning | Misapplication |
|---|---|---|
| SRP | One reason to change (one actor) | Dozens of one-method classes |
| OCP | Extension at known variation points | Plugin systems for things that never vary |
| LSP | Subtypes honor contracts | Inheritance for code reuse |
| ISP | Depend only on what you use | An interface per method |
| DIP | Abstractions at boundaries (I/O, vendors) | A DI container and interface for every class |
| DRY | One representation of each piece of knowledge | Merging code that merely looks alike |
| KISS / YAGNI | Simplest thing; no speculative features | Excuse to skip error handling, tests or security |

## State and errors
- Functional core, imperative shell (Bernhardt): pure logic over immutable data, I/O at the edges. OO for stateful resources with invariants.
- Default to immutable data. One source of truth per fact; derive the rest.
- Make illegal states unrepresentable with sum types:
```ts
// Bad: 8 representable states, 3 legal
type S = { loading: boolean; data?: T; error?: Error };
// Good
type S = { kind: "loading" } | { kind: "ok"; data: T } | { kind: "err"; error: Error };
```
- Validate at boundaries, trust types in the core. Never swallow exceptions; catch only what you can handle; log once, where the decision is made. Expected failures in types (`Result`, `Optional`), bugs crash with context. Errors must not leak data, fail open, or leave state half-changed (OWASP 2025 A10): make operations atomic or compensating.

## APIs and data
- Hyrum's Law: with enough users, every observable behavior is depended on. Expose as little as possible.
- Easy to use correctly, hard to misuse: typed IDs, no positional booleans, consistent errors, pagination, idempotency keys. Version deliberately; migrate with expand/contract. Prefer strict validation with clear errors over leniency.
- Data outlives code. Enforce invariants in the schema (NOT NULL, UNIQUE, FK, CHECK). Normalize by default; denormalize for measured read paths. Store UTC instants plus the zone where intent matters. Money as integer minor units or decimal.

## Smells
Code: Long Function, Large Class, Divergent Change, Shotgun Surgery, Feature Envy, Primitive Obsession, Middle Man, Speculative Generality, Global/Mutable Data. Architecture: Big Ball of Mud, God Object, Distributed Monolith, Golden Hammer, Lava Flow, package cycles.

## Concurrency
Data races; deadlocks (consistent lock order); check-then-act (`containsKey`+`put` → `putIfAbsent`); non-atomic read-modify-write; visibility (`volatile`/atomics); thread-confined APIs used off-thread (UI/main threads, game server threads); unawaited promises; unbounded task creation. Rule: share immutable data, or confine mutable data to one thread or actor.

## Correctness traps
- **Off-by-one**: half-open `[start, end)`; test 0, 1, many.
- **Time**: store UTC instants; DST days are 23 or 25 hours; monotonic clocks for durations; inject the clock.
- **Floating point**: `0.1+0.2≠0.3`; compare with tolerance; no float money; NaN≠NaN.
- **Unicode**: explicit UTF-8 (Java's default charset varied by platform before JDK 18); length ≠ bytes ≠ graphemes; locale-independent case ops (`Locale.ROOT`).
- **Null**: nullable types (Kotlin, TS strict, NullAway); validate at boundaries.
- **Resources**: try-with-resources / `use` / context managers; unregister listeners; bound every cache.

## Premature work
"Premature optimization is the root of all evil. Yet we should not pass up our opportunities in that critical 3%" (Knuth). Measure first. Premature generalization is the more common sin, especially in AI-generated code.

## Distributed calls
Fallacies: the network is reliable, latency is zero, bandwidth is infinite, the network is secure, topology doesn't change, there is one administrator, transport cost is zero, the network is homogeneous. Every remote call (HTTP, gateways, LLM APIs, queues) needs a timeout, bounded retry with jitter, idempotency and a partial-failure plan.

## Configuration drift
Hand edits make environments diverge. Use config as code, immutable images, one artifact promoted through environments, startup validation that rejects unknown keys, and drift checks (`terraform plan`, manifest vs deployed contents).

## Checklist: foundations and pitfalls
- [ ] Each module's purpose fits one sentence; boundaries follow likely change
- [ ] No pass-through layers, single-implementation interfaces or flag parameters
- [ ] Illegal states unrepresentable; one source of truth per fact
- [ ] Errors handled meaningfully or propagated with context; nothing fails open
- [ ] UTC storage, monotonic durations, injectable clock; no float money; explicit UTF-8
- [ ] Every remote call: timeout + bounded retry + idempotency
- [ ] Resources closed deterministically; caches bounded
