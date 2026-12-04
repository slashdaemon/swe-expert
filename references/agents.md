# Coding agents: failure modes, instructions files, supervision

Contents: where AI-generated code fails · benchmark claims · rules for agents · writing AGENTS.md / CLAUDE.md · supervising agents · checklist

## Where AI-generated code fails
- **Duplication over reuse**: moved (refactored) lines fell from 25% of changes (2021) to under 10% (2024); copy/pasted lines rose from 8.3% to 12.3%; an 8-fold rise in blocks with 5+ duplicated lines during 2024; two-week churn 3.1% → 5.7% (GitClear 2025, 211M lines, correlational). The viral "40% of AI code is reverted" figure is not in GitClear's reports; don't quote it.
- **Hallucinated packages**: 19.7% of recommended packages did not exist across 576,000 samples from 16 LLMs (commercial ~5%, open ~21%); repeats are predictable, which enables "slopsquatting" (Spracklen et al., USENIX Security 2025).
- **Insecure code**: 45% of samples introduced OWASP Top 10 flaws; bigger and newer models were not more secure; Java worst (>70% failure) (Veracode 2025, vendor, curated tasks).
- **Perceived vs real speed**: 16 experienced OSS developers on 246 tasks in their own repos took 19% longer with AI allowed while believing they were ~20% faster (METR RCT, July 2025, early-2025 tools). Measure, don't trust perception.
- **Code health amplifies errors**: AI defect risk at least 60% higher in unhealthy code (CodeScene 2026, vendor).
- Also: over-engineering, verbosity, outdated APIs for the pinned version, editing tests to pass, claiming success without running anything, sweeping unrequested changes.

## Benchmark claims
OpenAI stopped reporting SWE-bench Verified (Feb 2026) after an audit of frequently failed tasks found at least 59.4% had flawed tests rejecting correct solutions, plus contamination; it recommended SWE-bench Pro. Lessons: benchmark scores overstate real-world reliability, passing tests ≠ correct, and your repo's own tests and review are the benchmark that counts. Software engineering gained least from skills in SkillsBench (+4.5pp), so justify any coding guidance with an eval.

## Rules for agents
Explore → Plan → Code → Commit; for testable changes, write tests from input/output pairs, run and confirm they fail, commit them, then implement without modifying the tests (Anthropic, Claude Code best practices). Prefer deletion and reuse; remove what your change made obsolete. Verify every API and package against the pinned version's docs or source. Never weaken tests unless provably wrong, and say so. Stay in scope: list other issues. Stop and ask before destructive operations, security-sensitive changes, or after two failures of the same kind. Manage context: targeted search and reads, plans as summaries, subagents for independent investigation, a fresh context between unrelated tasks.

## Writing AGENTS.md / CLAUDE.md
Document commands, code style, testing instructions, repo etiquette and quirks; tune these files like prompts. Keep each file under ~200 lines ("Files over 200 lines consume more context and may reduce adherence", Claude Code memory docs). Generated context files changed task success by −0.5% to −2% while adding 20–23% cost (Gloaguen et al.), so write them by hand and keep only what an agent would get wrong.
Include:
- Build, test, lint commands that work on the first try from a clean checkout
- A ~10-line architecture map (where things live, entry points)
- Conventions that differ from language defaults
- "Never" rules (e.g. never commit secrets, never edit generated files, never deploy without approval)
- How to verify a change (which tests, which smoke run)
- Release steps
Add a rule when an agent makes a mistake worth preventing. Nest per-directory files in monorepos. For runtimes that drop loaded skills after compaction, a one-line pointer here ("for X, load skill Y") keeps routing alive.

## Supervising agents
Set acceptance criteria and ask for a plan first. Require evidence (test output, logs), not claims. Review the diff with `references/review.md`. Reject sprawling diffs. Measure outcomes (defects, churn, reverts), not felt speed. Grant least privilege; sandbox execution and network egress.

## Checklist: agent change
- [ ] Read the relevant code; searched for existing helpers
- [ ] Plan stated; scope limited to the request
- [ ] Tests written or run, output shown
- [ ] Imports and APIs verified at pinned versions
- [ ] No weakened tests or unrequested refactors; obsolete code removed
- [ ] Honest summary including what is unverified
