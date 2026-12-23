# PolicyLens delivery checklist

Phases 0–7 and milestones 1–4 are complete. Preserve their history. The Phase 8 control, rejected prompt, offline audit and clarification evaluation are recorded in [the experiment log](EXPERIMENT_LOG.md).

- [x] Phase 8 · Selected and checked the portfolio flow offline. Owner approved 120B and closed Phase 8.
- [x] Phase 9 · Verify selected lock, record split limitations and consolidate historical benchmarks.
- [x] EX-009 · Single approved final pass and protected review complete. Phase 9 approved.
- [x] Phase 10 · FastAPI backend verified. Milestone 5 approved.
- [x] Phase 11 · Responsive React chat and PDF navigation verified locally. Milestone 6 approved. Local live demonstration completed. Phase 12 preparation approved.
- [x] Phase 12 · [Public Hobby deployment and hosted smoke checks](DEPLOYMENT.md#phase-12-hosted-acceptance) completed by CLI. Hosted Actions execution remains unverified. Milestone 7 awaits review.
  - [x] Use permanent application limits for deployment. Keep the ordinary ceiling of 30 attempts per UTC day or a lower configured limit. Exclude the dated demo launcher and temporary allowances. Apply conservative token limits and preserve all provider windows, including across UTC midnight.
  - [x] Implement the dedicated PostgreSQL ledger and verify it across local database restarts.
  - [ ] Provision verified durable free storage with approval. Reserve attempts and tokens atomically before sending, retain uncertain charges and reconcile reported usage. Never initialize an empty replacement on restart. Block inference if accounting or Free-plan eligibility cannot be verified.
  - [x] Automatically start a new UTC application day without clearing history, rolling usage or outstanding reservations. Daily rollover grants no live authorization. Add lightweight per-session throttling alongside the global cap. A fresh session cannot increase shared headroom.
  - [x] Explain temporary waits, daily reset time, oversized requests and unavailable service separately. Preserve pending replies on temporary limits. Respect provider backoff without automatic retries.
  - [x] Prove these controls offline with mocked responses, concurrent submissions, process restarts, interrupted requests, missing storage, session changes and UTC rollover. Keep expenditure at ₹0. Obtain separate explicit approvals before live inference and deployment.
  - [x] Prepare manual private CI and release packaging. See [deployment gate](DEPLOYMENT.md).
  - [x] Prepare Vercel Hobby release, scratch storage, shared clarifications, offline validation and account guide.
  - [x] Verify Hobby capacity, Neon, protected Preview and public production. Check Actions billing before any future workflow run.
- [ ] Phase 13 · Deliver portfolio evidence, walkthrough, resume and interview materials. Review milestone 8.

Each phase needs separate approval. Live inference requires separate approval even within an approved phase. Keep GitHub private pending authorized publication review. Follow AGENTS.md sections 31, 37 and 39.

- [x] EX-008E · Selected and locked 120B. Phase 9 preparation approved.
