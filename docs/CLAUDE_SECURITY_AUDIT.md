# MASARA OS — Independent Security & Financial Integrity Audit (Claude)

- **Checkpoint audited:** `02c5865` (branch `main`)
- **Date:** 3 December 2026
- **Mode:** audit only. No application source, configuration, migration, dependency, database record or credential was changed. This file is the only file created in the repository.
- **Independence:** `docs/CODEX_SECURITY_AUDIT.md` was not opened before this analysis was complete.
- **Status:** COMPLETE. 16 findings (2 High, 6 Medium, 6 Low, 2 Info). Recommendation: **NO-GO**.

Evidence labels used below:

- **[STATIC]** established by reading source code.
- **[EXECUTED]** established by running a check; command and result are given.
- **[ASSUMPTION]** not verified; stated as a risk.

---

## Findings (recorded progressively)

_The summary table and verdict are completed at the end._

### F-01 · High · Final invoice amount is not validated against the accepted quotation (under- and over-billing)

- **Files:** `backend/billing.py:899-929` (`issue_invoice`), `backend/billing.py:267-290` (`figures`), `backend/billing.py:623-633` (`check_invoice_links`).
- **Explanation:** for a `final` invoice the backend treats the invoice lines as the *whole* contract value and deducts prior milestone billing (`revenue = net − prior`, `due = net − prior − advance`). Only non-final invoices are checked against `billing_plan(...)["remaining"]`. Nothing checks that a final invoice's total equals (or is at most) the accepted quotation total. The UI pre-fills the full quotation lines (`frontend/src/billing/Billing.tsx:699`), but the line items are editable and AGENTS.md states frontend checks are never financial controls.
- **Failure scenarios:** (a) quotation AED 1,000, milestone invoice AED 400, founder writes a final invoice for "the balance, AED 600" → prior 400 is deducted again; AED 200 billed, AED 400 of earned revenue is never invoiced or recognized. (b) A final invoice for AED 9,000 against a AED 1,000 quotation issues without any warning.
- **Evidence:** [STATIC]; executed probe P1/P1b (see "Executed tests").
- **Impact:** silent revenue and receivable understatement or over-billing on issued, immutable tax documents; corrections need credit notes and corrective invoices.
- **Remediation:** in `issue_invoice` (and draft save) require `final.total == quotation.total` (or compute the final invoice as "quotation total − prior − advance" server side), reject `net < prior`, and reject final totals above the accepted quotation unless an explicit, audited variation is recorded. Add tests for both cases.

### F-02 · High · Credit note on an advance invoice ignores advance already consumed (negative customer advance)

- **Files:** `backend/billing.py:1117-1150` (`create_credit_note`).
- **Explanation:** for an advance invoice the credit note debits 2200 Customer advances for up to the invoice total less prior credits. It never checks the customer's remaining advance (`L.advance_balance`). If the advance has already been applied to a final/milestone invoice (Dr 2200 / Cr 4000), the credit note drives the customer's advance balance negative (a debit balance on a liability control account). `docs/ACCOUNTING_DESIGN.md:50` requires debiting only the *residual* advance and a linked earned-revenue adjustment for the recognized part; `void_invoice` → `ledger.reverse` already enforces this (`backend/ledger.py:625-627`) but the credit-note path does not.
- **Evidence:** [STATIC]; executed probe P2.
- **Impact:** liability and revenue misstated; the customer receives a refundable credit for revenue that remains recognized; later invoices' advance suggestions use a negative balance.
- **Remediation:** cap advance-invoice credits at `min(creditable, advance_balance(cp))`, or split the credit between 2200 (residual) and 4000 (recognized portion) as the design requires.

### F-03 · Medium · "As of" receivable reports and aging use current balances, not balances at the date

- **Files:** `backend/ledger.py:530-566` (`open_items`, `aging` — no date filter on lines or settlements), `backend/billing.py:222-241` (`invoice_state` uses current `residual`), `backend/reports.py:143-152`, `backend/reports.py:325-353`, `backend/ledger.py:880` (`customer_credits` on the balance sheet).
- **Explanation:** `as_of` only changes the "days overdue" arithmetic. Items posted after `as_of` are included and settlements after `as_of` are already deducted. A historical aging/outstanding-invoices report or balance-sheet customer-credit figure is therefore wrong for any past date.
- **Evidence:** [STATIC]; executed probe P3.
- **Impact:** misleading historical receivable and collection reporting, including exported PDFs/XLSX used for decisions or audit.
- **Remediation:** filter `entries.effective_date <= as_of` and `settlements.effective_date <= as_of` in `open_items`/`applied_subquery` when `as_of` is given; filter invoices by `issue_date <= as_of`.

### F-04 · Medium · Receivables "reconciliation" tie-out in the outstanding-invoices report is a tautology

- **File:** `backend/reports.py:337-353`.
- **Explanation:** `other = ledger_total − invoice_total` and `ledger_net = ledger_total − credits`, so `reconciles = (invoice_total + other − credits) == ledger_net` is always true. It is not compared with the 1100 control-account balance, despite the note "Receivables per ledger equals the control account balance".
- **Evidence:** [STATIC] (algebraic identity).
- **Impact:** false assurance; any divergence between invoice balances and the ledger is hidden in the "Other open receivable items" line.
- **Remediation:** compare against `L.control_tie_out(db, "receivable", as_of)["ledger"]` and against open items not linked to invoices computed independently.

### F-05 · Medium · Finance file uploads are read and virus-scanned before authentication

- **Files:** `backend/finance.py:971-984` (`read_upload`), `backend/finance.py:987-1006`, `backend/finance.py:1009-1023`.
- **Explanation:** both finance upload routes call `read_upload` (stream up to 1 MiB, write it to a temp directory inside `.local/private`, run Windows Defender with a 30-second timeout) *before* `write()` performs identity, CSRF/origin and founder checks. CRM and project uploads authenticate first through `Depends(access)`.
- **Evidence:** [STATIC]; executed probe P4 (unauthenticated requests receive content-validation errors instead of 401).
- **Impact:** unauthenticated CPU/disk work and thread-pool exhaustion (each request can hold a worker for the scan); pre-auth attack surface on the scanner. Becomes High once the API is reachable from a network.
- **Remediation:** authenticate (identity + origin + CSRF + founder) before reading the body; enforce `Content-Length` before streaming; rate-limit uploads.

### F-06 · Medium · Database guard on issued documents can be bypassed by resetting `status` to `draft`

- **File:** `migrations/versions/0007_billing.py:36-45` (`documents_issued_guard`), `:68-79`.
- **Explanation:** the trigger freezes number, totals, snapshot and dates while `OLD.status <> 'draft'`, but does not forbid changing `status` itself back to `draft`. Once a row is `draft`, totals and lines can be edited and the row deleted, then set back to `issued`. The runtime account has `UPDATE, DELETE` on `documents` and `document_lines` (`scripts/local.py:236-241`). No application path does this today; the control is defence in depth against an application bug or SQL injection.
- **Evidence:** [STATIC]; executed probe P6 with the test runtime account.
- **Impact:** the "issued documents are immutable" invariant is not enforced by the database.
- **Remediation:** in the trigger, reject any transition from a non-draft status to `draft`, and restrict allowed transitions (issued→void/accepted/rejected/expired etc.).

### F-07 · Medium · Prepaid recognition is permanently blocked if a covered month is closed first

- **Files:** `backend/ledger.py:737-775` (`recognize_prepaid`), `backend/finance.py:1268-1304` (`close_period`).
- **Explanation:** recognition posts each due month dated at that month's end (bounded by today and the payment date). If that month's period is already closed, `ensure_period` raises 409 and the whole call aborts, so later months can never be recognized either. Period close does not check or warn about unrecognized due prepaid months (only expense requests and bank statements).
- **Evidence:** [STATIC]; executed probe P5.
- **Impact:** prepaid asset (1500) overstated and expenses understated indefinitely; the only workaround is a manual journal, which is blocked on the protected `prepaid` control (`backend/ledger.py:50`).
- **Remediation:** add a blocking close check for due-but-unrecognized prepaid months; when a month is closed, post its catch-up recognition in the first open period.

### F-08 · Medium · Encrypted, tested backups are not implemented

- **File:** `scripts/backup.py:16-29`.
- **Explanation:** backups are plain `mysqldump` SQL files in `.local/backups` on the same disk as the database. They contain password hashes, session digests, finance evidence files (stored as BLOBs) and all financial records. There is no encryption, no off-host copy, no retention policy and no automated restore test. A failed dump is printed but the script still exits 0. The approved scope (AGENTS.md, "encrypted backups with recovery testing") is not met.
- **Evidence:** [STATIC].
- **Impact:** a single disk loss destroys data and backups together; a copied dump discloses everything.
- **Remediation:** encrypt dumps (e.g. age/GPG with an offline key), copy off-host, exit non-zero on failure, and add a scheduled restore-into-scratch-schema verification that checks trial balance and row counts.

### F-09 · Low · Login lockout per email allows denial of service of the finance founder

- **File:** `backend/security.py:58-74`, `backend/main.py:65-69`.
- **Explanation:** more than 8 attempts per email per 10-minute window are rejected before the password is checked, so anyone who knows the finance founder's address can keep that account locked out. The per-IP cap uses `request.client.host`; behind a reverse proxy every user would share one bucket (60/10 min).
- **Evidence:** [STATIC].
- **Remediation:** combine IP+account buckets, add exponential back-off rather than a hard cap, and configure trusted proxy headers explicitly in production.

### F-10 · Low · Inconsistent and weak password policy; no second factor

- **File:** `backend/main.py:106-158`.
- **Explanation:** reset requires 14 characters, change requires 12 with a minimal check (not the email local part, ≥ 6 distinct characters, two hard-coded strings). There is no breached-password check and no TOTP/WebAuthn, although one account holds all financial authority.
- **Evidence:** [STATIC].
- **Remediation:** one policy (≥ 14), a breached-password list check, and mandatory 2FA for the finance-seat holder before production.

### F-11 · Low · Segregation of duties is absent for the finance founder (accepted design, residual risk)

- **Files:** `backend/finance.py:862-884` (self-approval only flagged), `backend/finance.py:916-967`, manual journals `backend/finance.py:433-463`.
- **Explanation:** the seat holder can submit, approve (`self_approved` is returned but not blocked), record and reimburse their own expense, post manual journals and close periods with no second approval. This follows the founder decision of one finance seat, but nothing compensates (no review queue or alert to the other founders).
- **Remediation:** notify all founders of self-approved requests, manual journals and reversals; add a periodic review report.

### F-12 · Low · CRM uploads hold the global CRM write lock while the body streams and is scanned

- **Files:** `backend/crm.py:49-64` (lock taken in `access`), `backend/crm.py:955-994`.
- **Explanation:** the `crm_lock` row is locked before the upload body is read and the up-to-30-second Defender scan runs, blocking every other CRM write meanwhile.
- **Remediation:** read and validate the body before taking the lock.

### F-13 · Low · Upload scanning is Windows-only and fails closed elsewhere

- **File:** `backend/crm_files.py:41-66`.
- **Explanation:** the scanner path is Windows Defender; on a Linux host every upload returns 503. Not a vulnerability, but a production blocker for the deployment plan.
- **Remediation:** pluggable scanner (e.g. ClamAV) with a tested Linux configuration.

### F-14 · Low · Stored files are not hash-verified on download

- **Files:** `backend/finance.py:1026-1046`, `backend/crm.py:998-1011`, `backend/projects.py:879-891`.
- **Explanation:** finance files store `sha256`, but downloads do not re-verify it; CRM and project files store no hash. AGENTS.md requires files to be "verified before access".
- **Remediation:** verify the stored digest before serving; add a digest column for CRM/project files.

### F-15 · Info · Negative amounts in CSV exports are prefixed with an apostrophe

- **File:** `backend/crm.py:1290-1296`.
- **Explanation:** the formula guard treats a leading `-` as a formula, so "-300.00" exports as text. Safe, but spreadsheet totals ignore such cells.
- **Remediation:** exempt values matching a plain decimal pattern.

### F-16 · Info · Production configuration does not exist yet

- **Files:** `backend/config.py:11-15`, `backend/main.py:33`, `scripts/serve.py:18-27`.
- **Explanation:** the app refuses any environment except development/test, binds to 127.0.0.1 with a self-signed certificate and trusts only host `127.0.0.1`. No HSTS, proxy, secret management, monitoring or log shipping is defined. This is expected before Phase 7, but it means the system cannot be deployed as-is.

### Not a finding (checked and cleared)

- **VAT:** no VAT is computed; VAT accounts are kept inactive until a policy is approved (`backend/finance.py:142`). This is a known open business decision, listed under remaining risks, not a code defect.

---

## Executed tests

All runs used `MASARA_ENV=test` against the isolated `masara_phase1_test` schema on the private MySQL instance (127.0.0.1:33317). The `books` fixture empties the test books before and after each test (`tests/ledger_reset.py` refuses any other schema). The development schema, founder accounts and `.local/private` were not touched.

| Run | Command | Result |
|---|---|---|
| Existing backend suite | `.venv\Scripts\python.exe -m pytest -q -p no:cacheprovider` | **111 passed**, 1 deprecation warning, 114.6 s |
| Audit probes (disposable file in the session scratchpad, not in the repo) | `pytest -q -s <scratchpad>/probe/test_audit_probes.py` | **7 passed** = all 7 suspected defects reproduced |

Probe output (verbatim, amounts in AED):

| Probe | Finding | Observed |
|---|---|---|
| P1 | F-01 | Quotation 1,000; milestone 400; final invoice written as 600 → `amount_due 200.00`, revenue 4000 = `600.00`, AR = `600.00` (400 of earned value never billed) |
| P1b | F-01 | Final invoice of 9,000 on a 1,000 quotation issued, `amount_due 9000.00` |
| P2 | F-02 | Advance 300 applied to final invoice; credit note on the advance invoice → HTTP 201, customer advance `-300.00` |
| P3 | F-03/F-04 | Invoice issued 2026-12-03 appears in outstanding invoices and aging "as of 2026-11-03" (aging total `500.00`); tie-out reports `reconciles: True` |
| P4 | F-05 | Unauthenticated uploads return `422 Plain UTF-8 text required` / `422 File content does not match…` instead of 401 |
| P5 | F-07 | Prior month closed with all checks green; prepaid recognition then fails `409 The period containing 2026-11-30 is closed`; `due_now 2` remains stuck |
| P6 | F-06 | Runtime account: issued invoice set to draft, total changed to 1.00, set back to issued → `('issued', 1.00, 1.00, 'MAS-INV-2026-001')` |

**Not executed:** Vitest, Playwright, TypeScript/ESLint/build (UI was not in the priority scope); dependency vulnerability scanning (`pip-audit` is not installed and `npm audit` would send the dependency list to an external service, which was not authorized); concurrency stress beyond the existing suite's concurrency tests; Linux PDF rendering; backup restore.

---

## Positive controls (verified by reading code; the suite exercises most of them)

- **Ledger gateway:** journals are written only by the `post_entry` SQL SECURITY DEFINER procedure, which re-checks open period, ≥ 2 lines, exact debit = credit, one positive side per line, active postable accounts and counterparties on control accounts (`migrations/versions/0006_finance.py:74-123`). The runtime account has only `SELECT` on `journal_entries`/`journal_lines`.
- **Immutability:** triggers block `UPDATE`/`DELETE` on finance events, journals, settlements, bank lines, payments, allocations and document events; closed periods cannot be reopened; finalized reconciliations are frozen.
- **Serialization:** every financial write runs in one READ COMMITTED transaction that locks the singleton `finance_lock`, re-reads the finance seat, applies an idempotency key with request fingerprint, and retries deadlocks/lock timeouts up to 3 times (`backend/finance.py:69-94`).
- **Money:** `Decimal` with explicit `ROUND_HALF_UP` to fils; float inputs rejected; JSON amounts are strings.
- **Corrections:** reversals mirror lines, compensate allocations, refuse reversing reversals or already-reversed events, and block reversing an invoice with live receipts or a consumed advance.
- **Authorization:** all routes require a session; finance reads require founder; writes require founder + CSRF + origin; official actions require the seat holder checked inside the locked transaction. No route changes the finance seat, admin flag or user roles; the runtime DB account cannot.
- **Sessions:** 256-bit random tokens stored as SHA-256 digests; `__Secure-`, HttpOnly, SameSite=Strict, path-scoped cookies; 30-minute idle and 12-hour absolute expiry; per-session CSRF token; password change revokes other sessions through a compare-and-set procedure.
- **Login:** Argon2id, dummy-hash timing equalization for unknown accounts, generic error message, HMAC-signed login challenge.
- **Output safety:** consistent HTML escaping in document rendering; previews served with a restrictive CSP and shown in `sandbox=""` iframes; global CSP, `nosniff`, `no-store`, `frame-ancestors 'none'`; CSV formula neutralization; uploads limited to 1 MiB, allow-listed types with magic-byte checks and AV scan.
- **Secrets:** `.local/` is git-ignored; no remote is configured.

---

## Remaining risks

- VAT/tax policy, statutory company details, cutover date and opening balances are still undecided; invoices carry no tax treatment.
- Founder accounts still use the shared initial password (`scripts/preflight.py` correctly blocks).
- No 2FA, no production topology, no off-host encrypted backups, no monitoring/alerting.
- Dependency CVE status unknown (scan not run).
- Single-person financial authority without compensating review.

---

## Summary

| ID | Severity | Area | Title | Evidence |
|---|---|---|---|---|
| F-01 | High | Billing | Final invoice not validated against quotation | Static + executed |
| F-02 | High | Billing | Credit note on consumed advance → negative advance | Static + executed |
| F-03 | Medium | Reporting | "As of" aging uses current balances | Static + executed |
| F-04 | Medium | Reporting | Tautological receivables tie-out | Static |
| F-05 | Medium | Security | Finance uploads processed before authentication | Static + executed |
| F-06 | Medium | DB integrity | Issued-document trigger bypass via status reset | Static + executed |
| F-07 | Medium | Accounting | Prepaid recognition blocked by closed month | Static + executed |
| F-08 | Medium | Operations | Backups unencrypted, untested, on-host | Static |
| F-09 | Low | Auth | Per-email lockout DoS / proxy IP bucket | Static |
| F-10 | Low | Auth | Weak/inconsistent password policy, no 2FA | Static |
| F-11 | Low | Governance | No segregation of duties for seat holder | Static |
| F-12 | Low | Availability | CRM lock held during upload scan | Static |
| F-13 | Low | Deployment | Scanner is Windows-only | Static |
| F-14 | Low | Files | Downloads not hash-verified | Static |
| F-15 | Info | Exports | Negative CSV numbers become text | Static |
| F-16 | Info | Deployment | No production configuration yet | Static |

No Critical findings. No authentication bypass, privilege escalation to the finance seat, SQL injection or unbalanced-journal path was found.

## Recommendation: **NO-GO** for production

Blocking items: F-01 and F-02 (issued financial documents can be wrong with no backend control), F-05 (pre-auth processing), F-06 and F-07 (integrity gaps), F-08 (no encrypted, tested backups), plus the open VAT policy, initial passwords, 2FA for the seat holder and the absent production configuration (F-16). The ledger core is well designed and the existing tests pass; re-audit after the fixes above with tests that reproduce probes P1–P6.

**Audit complete. Stopping for founder review.**
