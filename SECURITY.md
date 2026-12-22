# Threat model and zero-budget controls | Planned

|Boundary and risk|Control and verification|
|---|---|
|Question or PDF tries to change instructions|Separate untrusted fields from instructions. No tools or secrets in context. Test direct and indirect injection.|
|Generated claims or links mislead|Validate schema and references against supplied spans. Build links server-side. Review entailment separately because valid IDs can support unrelated claims.|
|File handler exposes private files|Manifest-only ID/version lookup, canonical path containment including symlinks, PDF type and page checks. Reject traversal and unknown versions.|
|Session or logging leaks data|Use synthetic content only. Keep opaque session handles private, bound history, expire state, restrict CORS, redact logs and keep debug excerpts local and off by default.|
|Provider receives excess data or costs accrue|Send minimal evidence, keep keys in environment, confirm free model and remaining allowance, enforce shared daily request/token caps before calls. Stop on exhaustion.|
|Slow or repeated requests exhaust CPU|Limit sizes, concurrency and rates. Set timeouts, bound transient retries within budget, respect retry-after and checkpoint evaluation progress.|

No real HR data is authorized. Residual risks include prompt manipulation, inaccurate reasoning, external retention, quota changes and viewer differences. Block release on credential leakage, arbitrary file access or unsupported paid use.

## Local backend scope

[Phase 10 limits](API.md#operational-limits) are process-local. Treat session tokens as temporary bearer secrets. They authorize no HR action. Serve only startup-verified PDF bytes by exact catalog ID. The application logs request ID, method, route template, HTTP status, outcome and duration. Disable separate access logs as documented. Never log bodies, session tokens or provider payloads. CORS does not authenticate users. Free quota and proxy trust require separate checks before any public demo.

## Hosted release boundary

Use the [allowlisted deployment process](DEPLOYMENT.md) and restricted PostgreSQL runtime role. The application never provisions a database. TLS certificate and hostname verification and channel binding are mandatory. Browser session identifiers are client-controlled and provide only lightweight throttling. Global reservations are independent of that identifier. Preserve usage history across releases. Do not enable paid fallback, automatic publication or live tests.

## Serverless conversation retention

Only synthetic input belongs in the demo. The dedicated conversation tables contain up to six recent message and response pairs per conversation plus source IDs, page numbers and the active clarification state. IDs are bound by a digest of two random browser UUIDs. Only a digest of the pending token is stored. Expiry is checked on consumption and expired rows are removed on later saves. Idle projects can retain expired rows physically until the next save. Restrict database access, review retention before public use and keep provider usage accounting separate. No transcript retrieval endpoint or identity guarantees.
