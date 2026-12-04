# Code review

Contents: what review does · approval standard · priority order · size · feedback · AI-generated code · checklist

## What review actually does
Defect-finding is the top motivation, but outcomes are "less about finding errors than expected": mostly code improvement, knowledge transfer and awareness, and "context and change understanding is the key" (Bacchelli & Bird, Microsoft, ICSE 2013). At Google (~9M changes): median change 24 lines, usually one reviewer, median latency under 4 hours (Sadowski et al., 2018). Review works because changes are small.

## Approval standard (Google Code Review Developer Guide)
Approve once the change "definitely improves the overall code health of the system", even if imperfect. Reject over-engineering: solve "the problem they know needs to be solved now, not the problem that the developer speculates might need to be solved in the future". Mark optional comments "Nit:".

## Priority order
1. **Correctness**: edge cases, error paths, concurrency, time, encoding, null.
2. **Security**: trust boundaries, injection, secrets, authz server-side (`references/security.md`).
3. **Design**: right place? reuses existing code? needless abstraction or layer?
4. **Tests**: would they fail if the code were wrong? Were any weakened?
5. **Size and simplicity**: dead code left behind, things the change made obsolete.
6. **Readability**: names by domain role, comments explain why.
7. **Performance** where it matters (hot paths, N+1, per-request allocation).
8. **Operability**: logs, flags, migrations, rollback.

## Size
"Review fewer than 200–400 LOC at a time… 200 LOC is a good limit; 400 is the absolute maximum" (SmartBear/Cisco, 2006; 2,500 reviews). Split refactor from behavior, stack dependent PRs, isolate mechanical changes (renames, formatting) into their own PR.

## Feedback and descriptions
Critique code, not people; explain why; label severity (`issue:`, `suggestion:`, `nit:`). Authors self-review first and write the description: what, why, how tested (with output), rollback.

## Reviewing AI-generated code
Treat it like code from a fast, well-read, overconfident contributor with no memory of your codebase.
- **Existence**: every package, import and API exists at the pinned version. ~20% of LLM-recommended packages in one study did not exist, and repeats are predictable enough to squat (Spracklen et al., USENIX Security 2025).
- **Duplication**: did it re-implement a helper that already exists? Search for it.
- **Insecure defaults**: 45% of samples across 100+ LLMs introduced OWASP Top 10 flaws; Java worst, XSS handled poorly (Veracode 2025, vendor study).
- **Scope creep**: unrequested refactors, reformatting, new config, new dependencies.
- **Weakened tests**: deleted assertions, new skips, changed expected values, broadened mocks.
- **Unverified claims**: require test and build output as evidence, not "should work".
- **Over-engineering and verbosity**: speculative options, wrapper layers, comments that restate code.
- **Outdated APIs**: idioms from an older version of the framework.

## Checklist: review
- [ ] Description: what / why / how tested / rollback
- [ ] Small, single-purpose diff; refactors separated
- [ ] Edge and error paths tested; tests not weakened
- [ ] No unjustified new dependency; no secrets; authz server-side
- [ ] No duplication of existing utilities; no speculative generality
