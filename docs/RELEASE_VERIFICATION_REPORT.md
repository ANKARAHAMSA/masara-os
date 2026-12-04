# Release verification · 4 December 2026

**Checkpoint `dedf9db` (revision 0012) · independent verification of [RELEASE_CORRECTIONS_REPORT.md](RELEASE_CORRECTIONS_REPORT.md) · no software release blocker found among the 19 items · production remains NO-GO on external requirements.**

## Method and preservation

- **Repository:** strictly read-only. I exported `dedf9db` with `git archive` to a scratch directory. The project's own `scripts/local.py` created a separate MySQL 8.0.46 data directory there, with fresh synthetic credentials, and migrated both schemas to 0012.
- **Instance isolation:** `db_connect` verifies `@@datadir`, so the copy could not attach to the workspace instance. The workspace instance was offline throughout and was not started.
- **Clean-up:** the disposable instance was shut down after checking its data directory, and the copy was deleted.
- **Changes:** the original repository, `.local`, databases, configuration and dependencies were not changed. This report is the only new file.
- **Not checked:** I could not independently confirm Codex's byte-level comparison of the real development data, because the real databases were neither started nor read.
- **Not repeated:** the full regression and the full audit. The evidence is targeted.

| Evidence | Result |
|---|---|
| Codex's targeted suites (`test_release_corrections.py` and `test_rules.py`), rerun in the copy | **38 passed** |
| My own probes (8 tests, written for this check and discarded with the copy) | **8 passed**. Each refusal was confirmed by its message, so none passed for an unrelated reason. |
| All 73 Python files compiled | 0 errors (the R16 preflight syntax error is gone) |
| `preflight.py` in the copy | Exit **1** with six named blockers (development profile). Exit **2** without `MASARA_ENV`. |
| Backup and restore in the copy | `--env test` archive: one file. A marker planted under development documents was **excluded**. Restore drill **passed** (639 rows, no ledger rows at that moment). |
| Dubai date | MySQL `DATE(UTC_TIMESTAMP()+4h)` equals Python `today()`. Browser `dubaiToday()` gives the next day at 20:01 UTC, including the year rollover (31 Dec 20:30 UTC gives 1 Jan). |

## Nine previously failed findings

| Item | Verdict | Evidence |
|---|---|---|
| R01 quotation ceiling | **Verified** | Codex's case (backdated final after a later advance) returned 409. My alternate orders: final issued first, then the advance, gave 409 "A final invoice was already issued". Milestones of 600 and 600 against 1,000 gave 409 "Billing would exceed the accepted total of AED 1000.00". |
| R21 duplicate cash | **Verified** | The mirror order of Codex's case (Billing with a reference, then Finance without one) gave 409 naming FN-000001. A separate deposit with its own reference was accepted, so there was no false positive. **Concurrency:** Billing (no reference) and Finance (reference) raced 3 times; each race produced exactly one 201 and one 409. A reversal releases capacity only from its own date. |
| R22 period close | **Verified** | Codex's first-statement case returned 409. Review of `BANK_GAPS`: coverage starts at the earlier of the first bank posting and the first statement. Open statements count as gaps. A finalized statement ending on the month end leaves no gap. The database `close_period` repeats the check and refuses a month that has not ended in Dubai. |
| R23 history and Dubai dates | **Verified, browser part not rerun** | Archiving a project kept its past profitability total (Codex test, rerun). Every frontend "today" default goes through `dubaiToday()`, and the backend `today()` is UTC+4. The `toISOString` calls that remain do date arithmetic on dates already resolved to Dubai. I did not rerun the 00:01 Dubai Playwright check. |
| R24 production books | **Verified (software)** | Posting needs roster, identities, statutory profile, an advance-exception review, and an opening review tied to the profile version and the last opening change. The check runs in Python and again in the `assert_books_ready` database procedure. Codex's test shows a reversed opening invalidating the approval until it is re-reviewed. One test, `test_policy_reference_without_opening_is_insufficient`, returns 409 because of identity blockers, not openings, so it proves less than its name says. `test_rules` covers the opening case on its own. |
| R34 project ownership | **Verified** | Codex's coordinated concurrency test passed (issue 201, conflicting move 409). `check_project_party` now locks the project row, and manual customer postings use the same rule. |
| N01 reimbursement | **Verified** | My probes: claim 150 with a 100 on-account payment left 50 owed. Reimbursing 50 left 0, and a further 1 was refused. Reversing the on-account payment restored 100 owed, which then reimbursed to 0. A reimbursement backdated before the claim was refused. `claimant_capacity` takes the lowest payable balance from the payment date forward. |
| R13 PDF publication | **Verified (Codex concurrency test)** | Two cold-cache readers both returned 200 with identical bytes. Through the runtime role, replacing the digest without a session was refused by the database. I did not design a separate race. |
| R16 production preflight | **Verified** | The CLI parses. Startup and the CLI share `readiness.blockers`. Production startup refuses unready books unless `MASARA_ONBOARDING=1`, which still requires the roster and host checks. The posting gate keeps enforcing readiness after startup. |

## Ten previously partial findings

| Item | Verdict | Evidence |
|---|---|---|
| R02 advances | **Verified (local), external review** | `advance_history_issues` records debits funded late or under a different actor, and any exception blocks production posting (Codex backfill test, rerun). I did not rerun it on real legacy data. |
| R05 uploads | **Verified** | A missing event and a closed claim stop before any scan (Codex test, rerun). |
| R06 documents | **Verified** | Probes through the runtime role, past the API: editing an issued total was refused ("Issued documents are immutable"). Inserting an issued invoice directly was refused ("Create a draft before issuing"). The digest test is under R13. Issue needs its own journal, matched by kind, reference, counterparty, issuer, date and amount. Codex's wrong-journal and wrong-digest test rolled back atomically. |
| R08 backup scope | **Verified (local), external remains** | See the marker test. Off-host custody remains with operations. |
| R09 lockout | **Verified** | An enrolled founder on a fresh browser completes MFA while the account bucket is full. Address limits stay active (Codex test, rerun). |
| R17 database boundary | **Verified** | `assert_actor` requires a live full session, an activated founder, the seat, MFA in production and recent verification for sensitive actions. A settlement insert without a session was refused. |
| R33 succession | **Verified** | `assert_actor` takes `finance_lock FOR UPDATE`, then reads the session and seat `FOR SHARE`. Locking reads see the latest committed state under any isolation level. Close and the production posting gate also require `READ COMMITTED`. Codex's succession test passed. |
| R20 renderer | **Local part verified, external remains** | The renderer's environment is now an explicit allowlist. Production still strips the sandbox and dry-run overrides. OS identity and limits need the host. |
| R26 denial audit | **Verified (local), external remains** | Unknown and expired cookies produce one bounded denial record (Codex tests, rerun). Off-host retention and alerting remain with operations. |
| R27 document hub | **Verified (local), external remains** | Counts come first, then the union is paged in SQL. A page past the end returns empty without a query. Production p95 remains unmeasured. |

## Remaining defects and observations

No software defect remains in the 19 items. Observations for founder review (not release blockers):

1. **Same-day duplicates (R21):** two genuinely separate cash receipts from one customer, of the same amount on the same day, are refused unless at least one carries a distinct bank reference. The 409 message says so. This is a deliberate trade-off.
2. **Tax treatment (R24):** the opening review accepts only the tax treatment `no_vat_charged`. Confirming that treatment is the accountant's decision.
3. **Onboarding mode (R16):** `MASARA_ONBOARDING=1` starts production with only the roster and host checks. The posting gate still enforces readiness. Operations should use the flag only during activation.
4. **Test naming:** the test noted under R24 should isolate the opening condition, or be renamed.

## External production requirements (unchanged)

- **Founders:** individual activation and MFA, finance-seat custody, R19 edge and service-worker acceptance.
- **Accountant:** tax treatment, statutory details and signed-off openings.
- **Hosting and operations:** R18 data ACLs, R20 renderer isolation, R25 and R31 release baseline, R08 off-host backups, R26 audit shipping, R27 capacity, R30 dependency attestation, and a working scanner.

Not deployed. Stopped for review.
