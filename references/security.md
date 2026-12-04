# Security

Contents: OWASP Top 10:2025 · injection · secrets · access control · supply chain · deserialization and crypto · LLM apps and MCP servers · checklist

## OWASP Top 10:2025
A01 Broken Access Control (now includes SSRF) · A02 Security Misconfiguration · A03 Software Supply Chain Failures (new) · A04 Cryptographic Failures · A05 Injection · A06 Insecure Design · A07 Authentication Failures · A08 Software or Data Integrity Failures · A09 Security Logging & Alerting Failures · A10 Mishandling of Exceptional Conditions (new: errors that leak data, fail open, or leave state half-changed).

## Injection
Parameterized queries only; argv arrays for subprocesses, never shell strings built from input; context-aware output encoding (HTML, attribute, URL, JS); no `innerHTML` with untrusted data.

## Secrets
Never in code, git history, logs, client bundles, mobile packages or shipped artifacts. Scan in pre-commit and CI (gitleaks, trufflehog), over full history during audits. On exposure, rotate: deleting the commit is not enough. Anything shipped to a client is public.

## Access control
Deny by default, enforced server-side. Validate every client message for identity, ownership, permission and range (in games: reach and rate). Least privilege for service accounts, tokens and CI.

## Supply chain
Lockfiles committed; versions pinned; minimal dependencies; automated update PRs (Renovate/Dependabot); checksum verification where the build tool supports it; review new dependencies like new code. Watch for typosquats and hallucinated package names: LLMs recommended nonexistent packages ~20% of the time in one study (commercial models ~5%, open models ~21%), with predictable repeats that enable "slopsquatting" (Spracklen et al., USENIX Security 2025). Verify a package exists, is the one you mean and is maintained before adding it.

## Deserialization and crypto
Deserializing untrusted data with Java serialization, pickle, `torch.load` without `weights_only=True`, or unsafe YAML loaders means remote code execution; use data-only formats (JSON, safetensors) and schemas. Crypto: vetted high-level libraries only; never hand-roll.

## LLM apps and MCP servers
- Prompts are code: version and review them. Delimit untrusted data; never let retrieved content act as instructions. Validate structured outputs against a schema.
- MCP: the protocol can't enforce safety, so hosts and servers must. "Treat the entire tool schema as a potential injection surface" (OWASP MCP Security Cheat Sheet). Validate all tool inputs (they come from model output shaped by possibly hostile context), sanitize outputs, least privilege per tool, sandbox local servers, no shared tokens, SSRF guards on URL-fetching tools.
- Never pair a tool that reads untrusted content with an unapproved exfiltration path (send, post, fetch arbitrary URL) in one agent.
- Pin and diff tool descriptions to catch silent changes ("rug pulls").
- Cap token spend; don't leak system prompts or secrets through tool output; authenticate inference endpoints.

## Checklist: security
- [ ] No secrets in repo, history, logs or artifacts; scanning on
- [ ] Queries and subprocesses parameterized; output encoded per context
- [ ] Authz enforced server-side on every request/message
- [ ] New dependencies verified to exist and vetted; lockfile committed
- [ ] No untrusted deserialization; errors fail closed
- [ ] LLM/MCP: inputs validated, least-privilege tools, no read-untrusted + exfiltrate pairing
