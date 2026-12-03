# Rule remediation after the final verification

**3 December 2026 · local development only · nothing deployed.** This responds to [FINAL_VERIFICATION_REPORT.md](FINAL_VERIFICATION_REPORT.md): 12 failed and 19 partially verified items. Each fix changes the business rule or the database boundary, not only the scenario that exposed it. Status below is this agent's claim and **awaits independent Codex verification**.

Key: **Fixed** means the software rule is changed and tested. **Fixed, external remains** means the software part is done, and the rest needs a founder, the accountant or the hosting owner. **Partial** means a software gap is still open. **External** means no software change can close it.

## What changed at the rule level

- **Advances are open items** (R01, R02, R07).
  - Every advance debit is allocated to the advance credits it consumes.
  - Migration 0011 allocates the existing debits FIFO.
  - Final invoices apply the whole remaining advance of their quotation family.
  - Issue recomputes the figures at the issue date and returns 409 if the draft has gone stale.
  - Credit notes and recognition can use only their own funded items, dated on or before the operation.
  - A reversal cannot undo an advance credit that has already been consumed.
- **The database binds identity** (R17, R33).
  - `post_entry`, `close_period` and the settlement trigger accept an actor only when the connection carries that actor's live, full session and the actor holds the finance seat.
  - Each one takes the finance lock first.
  - Settlements need an open period.
  - The pool clears the session variable when a connection is returned.
- **Document lifecycle is enforced per kind in the database** (R06, R13).
  - Draft documents can go only to draft, issued or void.
  - Issuing an invoice or credit note requires its posting.
  - Quotations can change only to accepted, rejected or superseded.
  - An invoice or receipt can be voided only after its reversal or payment reversal is posted.
  - Every commercial field is frozen. Links and the PDF digest can be filled once, from empty.
  - A PDF whose digest is already recorded is never replaced. A re-render that differs returns 409 and asks for a restore.
- **One cash movement, one posting** (R21). Duplicate detection runs across billing and finance. It compares account, side, amount, date and bank reference, or counterparty when there is no reference.
- **Close needs bank-statement coverage** (R22). Every bank-control account needs statements that cover the month from its first posting. Statements cannot start inside a closed period.
- **Production readiness gates every posting** (R24).
  - Every posting needs a tax-policy reference and a cutover date. Only opening balances may be dated before the cutover.
  - Issued snapshots record the policy reference, cutover, tax number and the tax charged.
- **Initial accounts identify no one** (R15).
  - An account still on its initial password gets no session anywhere.
  - Activation goes only through the custodian recovery token, under the full password policy.

## Item status

| Item | Was | Now | Evidence (tests in `tests/test_rules.py` unless named) |
|---|---|---|---|
| R01 | Failed | Fixed | `test_stale_final_draft_cannot_exceed_the_quotation`, `test_advance_milestone_void_and_final_stay_within_the_total` |
| R02 | Failed | Fixed | `test_advance_credits_and_recognition_use_only_their_own_funded_items` |
| R06 | Failed | Fixed | `test_issued_documents_follow_their_kind_lifecycle` (direct SQL against the trigger) |
| R08 | Failed | Fixed, external remains | Checker recomputes snapshot hashes, requires every referenced PDF and publishes restored files. Backup counts rows from the dump itself and takes `--env`. Populated drill: 9 lines, AED 5,700.00 balanced, 2 PDFs verified. Off-host custody and a production run are hosting tasks. |
| R12 | Failed | Fixed | Text uploads are scanned and fail closed. A production profile without a signing key is refused. `test_text_uploads_fail_closed_without_a_scanner` |
| R15 | Failed | Fixed, external remains | `test_initial_password_never_identifies_a_founder` (test_phase7). All four founders must activate and enrol 2FA. |
| R17 | Failed | Fixed | `test_settlements_need_the_seat_holders_live_session_and_an_open_period`. Posting probe in `test_finance.py` covers bound, other-founder and unbalanced cases. |
| R21 | Failed | Fixed | `test_the_same_bank_movement_is_refused_across_billing_and_finance` |
| R22 | Failed | Fixed | `test_statements_cannot_start_inside_a_closed_period`, `test_close_waits_for_bank_reconciliation`, close test with coverage gaps |
| R24 | Failed | Fixed, external remains | `test_production_postings_need_policy_and_cutover`. The applicable tax treatment and reconciled openings are accountant decisions. |
| R34 | Failed | Fixed | `test_project_client_cannot_move_under_issued_documents`. Quotation issue also rechecks the project's party. |
| N01 | Failed | Fixed | `test_reimbursement_reversal_and_on_account_payment_share_one_balance` |
| R03 | Partial | Fixed | `test_receipts_history_does_not_change_after_a_later_reversal` |
| R05 | Partial | Fixed | `test_upload_target_is_authorized_before_any_byte_is_scanned` |
| R07 | Partial | Fixed | `treatment` widened to 24 characters. `test_prepaid_must_be_recognised_before_close` now reverses a recognition in the next month and catches up. |
| R09 | Partial | Fixed (residual by design) | `test_known_device_is_not_locked_out_by_account_wide_attempts`. A browser the account has never used still shares the account-wide bucket. |
| R10 | Partial | Fixed | Recovery applies the full policy with name and verifier. TOTP and recovery codes are consumed by a conditional UPDATE. `test_second_factor_codes_are_consumed_atomically` |
| R11 | Partial | Fixed | Through N02 |
| N02 | Partial | Fixed | `test_transparency_counts_are_server_side_and_exclude_credit_notes`. The bell uses the server's 7-day count. |
| R13 | Partial | Fixed | `test_missing_pdf_is_not_silently_replaced`. Temp files use unique names, and the digest is written only if empty. |
| R23 | Partial | Fixed | Receipts as in R03. Project profitability uses issued and voided invoices, less voids by reversal date. |
| R26 | Partial | Fixed, external remains | `test_expired_session_denials_are_recorded_once_per_window`. Off-host log shipping and alerting are hosting tasks. |
| R28 | Partial | Fixed | `test_export_renders_the_previewed_snapshot` (stored, hashed report snapshot) |
| R29 | Partial | Fixed | `test_subscription_expensed_excludes_the_prepaid_balance` (new `prepaid_held` field) |
| R33 | Partial | Fixed | Routines take the finance lock and bind the seat holder's session (as R17). A dedicated test racing a seat transfer against a direct routine call was **not** added. The lock order makes it serial. |
| R27 | Partial | Fixed, external remains | Report export commits before rendering. The document hub filters, orders and pages in SQL for each source. Production p95 needs the host. |
| R16 | Partial | **Partial** | Preflight requires an explicit `MASARA_ENV` and performs a real scanner probe. Production startup refuses a wrong roster (`test_production_startup_refuses_a_wrong_roster`). Startup does **not** yet refuse missing MFA, activation, policy or cutover. Preflight checks those, and running it stays a deployment step. |
| R20 | Partial | Fixed, external remains | The renderer runs in a temporary working directory. Production strips the sandbox-disable and dry-run overrides. OS identity and mount boundary need the host. |
| R18 | Partial | External | The MySQL data ACL must be changed by the account that owns `.local/mysql-data`. |
| R19 | Partial | External | Founders must accept the shared-origin risk and confirm the public edge inventory. |
| R30 | Partial | External (local evidence added) | Online `npm audit` against the live registry on 3 December 2026: 0 vulnerabilities. The release attestation remains a hosting task. |

Unchanged: R25 and R31 (external); R04, R14, R32, R35 and R36 (verified).

## Remaining software defect

- **R16:** application startup enforces only the roster, not the full preflight. This is not marked resolved.

## External production requirements (not software defects)

| Owner | Items |
|---|---|
| Founders | Activation and 2FA (R15), shared-origin acceptance (R19) |
| Accountant | Tax policy reference, cutover date and reconciled openings (R24) |
| Hosting | ACL (R18), renderer identity (R20), MySQL release (R25), runtime baseline (R31), off-host backups (R08), log shipping (R26), p95 (R27), release attestation (R30) |

## Verification (sequential, 3 December 2026)

- **Pytest:** 153 passed.
- **Browser suite:** 16 passed. In the full run, `projects.spec` failed once: the test schema keeps project data between runs, and this run's task fell off page one of 30. The spec now searches for its own task and passes. This was a test-fixture problem, not a product change.
- **Frontend:** Vitest 23 passed. TypeScript, `npm run lint` and the build are clean.
- **Backup and restore:** backup `masara-post-rule-integrity-20261203-210253` passed the restore drill for development and test. Development shows 222 rows; earlier reports said 190, the difference is sign-in activity from founder checks (sessions, login buckets, audit events). Business records are unchanged (for example 6 leads, 6 follow-ups, 21 accounts, 0 journal lines). The populated test drill also passed. The first backup attempt found a variable-shadowing bug in `backup.py`, which is now fixed.
- **App and founders:** the app was restarted on the new code, and `verify_founders.py` passed. All four founders are still awaiting individual activation.
- **Migration 0011:** applied to both schemas. Existing records are preserved. No posted financial record is rewritten; legacy advances gain allocation rows only.
- **Constraints:** no new dependency, AED 0 software cost, UI and document designs unchanged.
