# MASARA OS · Phase 7 consolidated remediation

Sources: the [Codex audit](CODEX_SECURITY_AUDIT.md) (H01–H15, M01–M15, L01–L03) and the [Claude audit](CLAUDE_SECURITY_AUDIT.md) (F-01–F-16), both taken at checkpoint `02c5865`. Duplicate findings are merged into one register entry (R01–R36). Two items come from the Phase 7 brief (N01, N02).

**Recommendation: NO-GO for production**, pending the founder, accountant and hosting items in [Remaining blockers](#remaining-blockers). Every locally achievable fix is in place and verified. No High finding is silently accepted: each one is either fixed or listed as a named blocker with an owner.

Status values:
- **Fixed**: code change plus test evidence.
- **Mitigated**: partly fixed; the residual risk is stated.
- **Blocker**: needs a founder, accountant or hosting decision.
- **Decision**: wording or behaviour that awaits a founder choice; the current behaviour is safe.

## Safety and data preservation

| Step | Evidence |
|---|---|
| Backup before any change | `masara-pre-phase7-20261203-182001.backup` (AES-256-GCM, 1,361,964 bytes). `scripts/restore_check.py` restored both schemas into the scratch schema `masara_restore_drill`. Row counts, journal balance, allocation and snapshot checks passed. |
| Backup after the changes | `masara-masara-post-phase7-20261203-190517.backup` (2,816,044 bytes, 14 files). Restore drill passed: development 190 rows in 3.5 s; test 20,019 rows in 4.2 s. |
| Existing records | Development holds the same 190 rows as before Phase 7. Migrations 0009 and 0010 are additive. No posted journal, settlement or issued document was rewritten. Replaced routines and triggers are restored on downgrade. |
| Deployment | Nothing was deployed. The public website, DNS and credentials were not touched. `.local/private` contents were never printed or committed. |

## Verification (executed in this phase, run one after another)

| Suite | Result |
|---|---|
| Pytest (test schema) | 132 passed. Includes `tests/test_phase7.py` (21 regressions) and the existing financial concurrency tests. |
| Vitest | 23 passed (Vitest 5.1.2) |
| Playwright (`scripts/browser_tests.py`) | 15 passed: account, billing, crm ×2, finance ×2, projects ×2, security ×2 (new), workspace ×5 |
| TypeScript / ESLint / production build | Clean / clean / built |
| `npm audit` | 0 vulnerabilities |
| Restore drill | Passed for both schemas (see above) |
| Restarted app (`stop.ps1`, `start.ps1`) | `verify_founders.py`: all checks passed. The four founders are locked to activation; retired accounts are refused. Live headers checked: CSP, XFO DENY, COOP and CORP; a service-worker request gets 403 and a foreign Host header gets 400. |
| `preflight.py` (development) | Exits 1 with founder, accountant and hosting blockers only. The roster and seat checks pass. |

Audit probes P1–P6, which reproduced the defects in the Claude audit, are restated in `tests/test_phase7.py` with the corrected expectation, and all pass.

## Register

| ID | Sources | Topic | Status | Resolution and evidence |
|---|---|---|---|---|
| R01 | F-01, H09 | Final invoice ceiling, quotation-family binding | **Fixed** | A final invoice must restate exactly the accepted quotation total, otherwise 409. Only one revision per quotation family can be accepted; accepting one voids sibling draft revisions. Test: `test_final_invoice_must_restate_the_quotation_total` (P1, P1b). |
| R02 | F-02, H10 | Advance credit after recognition | **Fixed** | Advance credit notes are capped by the customer's advance balance (now and at the note date) and by the parent's unapplied advance. Test: `test_advance_credit_after_recognition_is_refused` (P2). |
| R03 | F-03, H11 | As-of balances, backdated allocations, future compensations | **Fixed** | Residuals, open items, aging, balance-sheet credits and tie-outs filter on the effective date. A settlement may not exceed the minimum residual at its date and every later date. Compensations cannot be future-dated. Test: `test_as_of_aging_excludes_later_invoices` (P3). |
| R04 | F-04, H11 | Receivables tie-out tautology | **Fixed** | The outstanding-invoices tie-out now compares invoice balances, plus other receivable items, with the ledger control total. It no longer compares a figure with itself. Covered by `tests/test_reports.py`. |
| R05 | F-05, F-12, M01 | Pre-auth upload processing; lock held during scan | **Fixed** | Session, origin and CSRF checks (founder for finance) run before any byte is read. Size is checked from Content-Length and while streaming. Business locks are taken only after validation and scanning. Test: `test_uploads_are_refused_before_any_byte_is_processed` (P4): finance, CRM and project uploads all return 401. |
| R06 | F-06, M04 | Issued-document lifecycle | **Fixed** | Trigger `documents_issued_guard`: an issued document may only move to accepted, rejected, superseded or void. Parentage, family, type, prior billing, applied advance and project are frozen. Line-update checks cover the old and new parent. Runtime has no DELETE on documents. Test: `test_runtime_identity_cannot_reopen_an_issued_document` (P6). |
| R07 | F-07 | Prepaid recognition after a closed month | **Fixed** | A close is refused while prepaid recognition is due. A month that falls in a closed period is caught up on the first open day, with "(catch-up after close)" in its description. Test: `test_prepaid_must_be_recognised_before_close` (P5). |
| R08 | F-08, H05 | Encrypted, verified backups | **Fixed** (off-host copy is a blocker) | `scripts/backup.py`: single-transaction dumps with routines and triggers, plus the PDF cache and a SHA-256 manifest. Sealed with AES-256-GCM, verified before publishing, and any failure exits non-zero. `scripts/restore_check.py` runs an isolated restore with reconciliation. The key is `.local/private/backup.key`; storing it and the archives off-host is a hosting task (B4). |
| R09 | F-09, L02 | Login throttling lockout | **Fixed** | Buckets: account+address (8 per 10 min), account-wide (30) and address (60). A stranger can slow a founder but not lock them out from their own address. Forwarded addresses are trusted only from configured proxies. Test: `test_one_attacker_cannot_lock_a_founder_out`. |
| R10 | F-10, M05, M06 | Password policy, recovery epoch, 2FA, reauthentication | **Fixed** | Policy: 14+ characters, rejects name, company and initial passwords and the current one. Recovery and activation codes are bound to a credential epoch that every credential change increments. TOTP (RFC 6238) secret is sealed with AES-GCM; 8 hashed single-use recovery codes; replay is refused. Sensitive actions (journals, openings, reversals, closes, voids, payment reversals, company profile) need authentication within 15 minutes. Tests: `test_two_factor_sign_in_and_replay`, `test_sensitive_actions_need_recent_authentication`, `test_codes_die_with_any_credential_change`, `test_weak_passwords_are_refused`; e2e `security.spec.ts`. |
| R11 | F-11 | Finance seat transparency | **Fixed** | See N02. |
| R12 | F-13, F-16, M02 | Linux scanner, production configuration | **Fixed** (host install is a blocker) | Scanner: `MASARA_SCANNER`, Defender on Windows, `clamdscan`/`clamscan` elsewhere; fails closed with 503. `MASARA_ENV=production` requires a private profile (https origin, hosts, DB host and port, MFA key, auth and runtime credentials) and enables HSTS and mandatory 2FA for the seat. Installing ClamAV on the host is B3. |
| R13 | F-14, M03 | File and PDF byte verification | **Fixed** | SHA-256 stored per attachment (backfilled by migration 0009) and checked on every download; a mismatch returns 409 and is not served. The cached PDF is verified, quarantined on mismatch, written atomically and per environment (`.local/documents/<env>`). Downloads are audited with their target. |
| R14 | F-15 | CSV negative amounts | **Fixed** | `safe_cell` leaves plain signed decimals numeric. Formula-like text is still neutralised. Test: `test_exports_keep_negative_amounts_and_large_values_exact`. |
| R15 | H01 | Shared bootstrap password; individual activation | **Fixed** (founders must activate: B1) | While `password_initial` is set, everything except `/me`, password change, logout and reauth returns 403 with `X-Account-State: activation`. The UI shows only activation. Custodian codes: `python -m backend.recovery --activate <email>`. Verified live: `verify_founders.py`. Test: `test_initial_password_allows_only_activation`. |
| R16 | H02 | Preflight roster and designated seat | **Fixed** | `scripts/preflight.py` checks: exactly the four approved founders active and marked founder, no other active account, no administrator, seat = shahin@masaraai.com, every founder activated with 2FA enrolled, tax policy and cutover recorded, scanner, backup key and production profile present. |
| R17 | H03 | Runtime database identity boundaries | **Fixed** | Separate `auth_<env>` identity for sign-in, sessions and MFA. Runtime has column-limited SELECT on users (no hashes or secrets), SELECT-only on sessions (activity refreshed through `touch_session`), and no DELETE on documents. `post_entry` and `close_period` accept only the seat holder as actor. The `settlements_authorized` trigger requires a positive amount and the seat holder. Test: `test_runtime_identity_cannot_read_credentials_or_forge_sessions`. |
| R18 | H04 | Local file and database ACLs | **Mitigated** | `.local/private`, `.local/documents` and `.local/backups` now carry only the workspace account and the service account (`MASARA_SERVICE_ACCOUNT`); Authenticated Users and Users lost access. `scripts/local.py harden` re-applies this. `.local/mysql-data` belongs to the account that runs MySQL (`CodexSandboxOffline`), so this account cannot change it. Run `harden` as that account or an administrator (B5). |
| R19 | H06 | Shared-origin deployment | **Mitigated** (founder acceptance: B6) | Kept as instructed: ERP at `/admin`, API at `/api/erp/v1`, no subdomain. Added: strict app CSP (no inline script, `worker-src 'none'`, `frame-ancestors 'none'`), COOP and CORP same-origin, any request carrying `Service-Worker` refused, exact Host allowlist, `__Secure-` host-only cookie scoped to the API path, `Clear-Site-Data` on logout, Origin and CSRF checks on every write, reauth on sensitive actions. The residual risks are listed under [Residual shared-origin risk](#residual-shared-origin-risk). |
| R20 | H07 | PDF renderer containment | **Fixed** | `chromiumSandbox: true` unless `MASARA_PDF_NO_SANDBOX=1`. JavaScript off, offline, service workers blocked, and every request except the input file and `data:` aborted. The child gets an allowlisted environment (no DB secrets). Two slots with a 20 s queue bound, then 503. Tests: `tests/test_pdf_platform.py`. |
| R21 | H08 | Duplicate events without references | **Fixed** | Reference-less income, expense, receipt, payment and transfer get an automatic economic key (kind, counterparty, cash account, amount, date). A second identical post returns 409 with an explanation. Test: `test_identical_reference_less_events_are_not_posted_twice`. |
| R22 | H12 | Close with unfinished bank reconciliation | **Fixed** | A close requires finalized statements through the period end, an AR/AP tie-out and recognised prepaids, and reports every failing check together. Statements cannot be imported into a closed period. Test: `test_close_waits_for_bank_reconciliation`. |
| R23 | H13 | Incremental billing and report month ranges | **Fixed** | "Invoiced" is now new billing (amount due, advances included once, voids deducted). Revenue recognition shows face, new billing, advances, advances applied, voided, credit notes, revenue, cash and receipts. Month ranges are capped at 36 (422 beyond). The e2e expectation was corrected from 3,250 (advance counted twice) to 2,450. Tests: `tests/test_reports.py`, `billing.spec.ts`. |
| R24 | H14 | Statutory, tax-policy and cutover gate | **Fixed** (values are a founder/accountant task: B2) | Migration 0010 adds `tax_policy_ref` and `cutover_date` to the company profile, editable by the seat in Settings. In production, invoice issue is refused until both are recorded and for dates before the cutover. No tax policy is invented. Test: `test_production_invoicing_needs_recorded_tax_policy`. |
| R25 | H15 | MySQL 8.0 end of life | **Blocker** (B7) | Choosing a supported InnoDB release is a hosting decision. Migrations, triggers, definer routines, concurrency tests and the restore drill must be re-run on that exact release. |
| R26 | M07 | Audit context and unbounded denial records | **Fixed** | Audit rows carry target and detail: file downloads, PDF renders, reimbursements, self-approvals, MFA and recovery events. Session denials are recorded only for real sessions (expired or awaiting MFA); random cookies write nothing. Off-host tamper-evident audit shipping remains part of B4. |
| R27 | M08 | Report and PDF capacity | **Mitigated** | PDF rendering releases the database transaction before rendering, has 2 slots with a 20 s queue bound, and caches verified bytes. Report month ranges are capped. Residual: the document hub still sorts in memory before paging. Acceptable for four users; measure p95 on the production host before scaling (B8). |
| R28 | M09 | Export snapshot, XLSX precision | **Mitigated** | XLSX writes numeric cells only up to 15 significant digits; larger values stay exact as text. Residual: an export re-runs the report rather than reusing the preview snapshot. Passing `as_of` (and an end date) makes it deterministic for closed periods. |
| R29 | M10 | Subscription "paid" labels | **Fixed** | Figures summed from recognised expenses are labelled "Expensed to date" in the UI, report, CSV and summary card, because some may still be payable. |
| R30 | M11 | Vitest and Tinypool advisories | **Fixed** | Vitest 3.2.7 upgraded to 5.1.2 (dev only, free); `npm audit` reports 0 vulnerabilities and 23 unit tests pass. |
| R31 | M12 | Runtime baseline (Node, artifact hashes) | **Blocker** (B8) | Build an attested release on a patched OS, Node, Python, browser and database, with locked digests, on the production host. |
| R32 | M13 | CSP override of document previews | **Fixed** | Middleware only sets the app CSP when a route has not set its own. The document preview keeps its restrictive policy (`base-uri 'none'; form-action 'none'; frame-ancestors 'self'`) and `X-Frame-Options: SAMEORIGIN`. Covered by `billing.spec.ts` previews. |
| R33 | M14 | Seat succession and posting lock | **Fixed** | Onboarding locks `finance_lock` before changing the seat and revokes the previous holder's sessions. The database routines and the settlement trigger refuse any actor that is not the current holder. |
| R34 | M15 | Project and client relationship on billing | **Fixed** | `check_project_party` runs on drafts and at issue. Test: `test_billing_rejects_a_project_of_another_client`. |
| R35 | L01 | Quotation revision permission wording | **Decision** | Behaviour unchanged and safe: any founder may prepare a revision draft, and only the seat issues it. `docs/RBAC_MATRIX.md` now states this in both places. The founders may decide to restrict drafting (B9). |
| R36 | L03 | Finance GET creating reminders | **Fixed** | Renewal notices are derived on read. GET routes write nothing (`test_subscriptions_and_renewal_reminders` asserts 0 reminder rows after reads). |
| N01 | Brief | Founder reimbursements and balances | **Fixed** | See [Founder reimbursements](#founder-reimbursements). Tests: `test_partial_and_full_reimbursement_recognise_the_expense_once`, `test_concurrent_reimbursements_cannot_overpay`; e2e `security.spec.ts`. |
| N02 | Brief | Transparency notifications | **Fixed** | `/finance/alerts` returns `transparency`: self-approved requests, manual journals, opening balances, event reversals and allocation reversals from the last 30 days, visible to every founder. The bell counts the last 7 days. Self-approval also needs a note of 10+ characters and writes an audit row. Tests: `test_transparency_feed_shows_manual_journals_and_reversals`; the self-approval case is in `test_founder_permissions`. |

## Founder reimbursements

1. **Recording.** A founder submits a request with `paid_by = claimant`. The seat may approve only when the request has a receipt attached or a documented exception in `receipt_note`. A personal payment can only be recorded as a payable to that founder's claimant account. The expense is recognised once per request: the request moves to `recorded`, the dedupe base is `request|id|generation`, and subscription payment requests refuse a second open request.
2. **Balances.** `GET /finance/reimbursements` (any founder) lists, for each of the four founders, the open items owed, the outstanding total (net of any payment on account) and the amount reimbursed to date.
3. **Repayment.** `POST /finance/reimbursements` (seat only) pays a founder fully or partly. Allocation is oldest item first, or to named items. More than is owed returns 422; nothing owed returns 409. Repayment only settles the payable and never posts a second expense. Two parallel full repayments give one 201 and one 409.
4. **Interface.** Finance → Expense requests → "Founder reimbursements" shows the panel to every founder; only the seat sees the Reimburse button.

## Residual shared-origin risk

The ERP shares the scheme, host and port of masaraai.com. These controls cannot remove the following risks:

- Any script running on the public site (a compromised tag, CMS plugin or injected content) runs with the founder's browser authority at that origin. It can call `/api/erp/v1` with the session cookie and read the CSRF token from `/me`. CSP and Origin checks do not stop same-origin script.
- A public-site service worker could intercept `/admin` navigations if one were ever registered. The API refuses requests that carry the `Service-Worker` header and the app CSP sets `worker-src 'none'`, but a worker registered by public pages is outside the ERP's control.
- Cookies set by the public site on the same host could shadow non-`__Secure-` names. The session cookie uses the `__Secure-` prefix, is host-only, `HttpOnly` and `SameSite=Strict`, and is scoped to the API path.

Required public-site controls for production (B6):
- no third-party scripts or tags on masaraai.com
- no service worker
- a strict CSP on public pages
- the edge must route `/admin` and `/api/erp/v1` only to the ERP

The founders must accept this residual risk in writing, or approve a dedicated origin later.

## Remaining blockers

| # | Owner | Action |
|---|---|---|
| B1 | Each founder | Activate an individual password: Settings, or a custodian code from `python -m backend.recovery --activate <email>`. Enrol two-factor (mandatory for Shahin in production). |
| B2 | Founders + accountant | Record the approved tax-policy reference and the cutover date in Settings → Company and document settings. Phase 7 invents neither. |
| B3 | Hosting | Install and update a malware scanner (ClamAV or Defender) on the production host. Uploads fail closed until then. |
| B4 | Hosting | Off-host storage for the backup key and the encrypted archives, a scheduled backup and restore drill, and off-host audit shipping. |
| B5 | Workspace owner or administrator | Run `scripts/local.py harden` as the account that owns `.local/mysql-data` (currently `CodexSandboxOffline`), or move MySQL to a dedicated service account and set `MASARA_SERVICE_ACCOUNT`. |
| B6 | Founders + website owner | Accept the residual shared-origin risk and enforce the public-site controls above. |
| B7 | Hosting | Select a supported MySQL release and re-run the full verification and restore drill on it. |
| B8 | Hosting | Patched runtime baseline (OS, Node, Python, Edge or Chromium), production profile `.local/private/production-runtime.json`, TLS at the edge, trusted proxy list, and p95 capacity measurement. |
| B9 | Founders | Decide whether non-seat founders may prepare quotation revision drafts (L01). |

`scripts/preflight.py` encodes B1, B2, B3, B4 (backup key present) and B8 (production profile present) and exits 1 until they are done.
