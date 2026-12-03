# Testing and acceptance strategy

Use synthetic records in an isolated ERP environment. The primary oracle is a ledger whose expected balances can be calculated by hand. Compare the ledger, aging and generated documents against that same fixture.

## Golden close fixture

Use two open months, four founders including one finance holder, an employee, an employee admin, two unrelated project teams, one client and one supplier. The following figures are AED, under the hypothetical tax policy in [accounting design](ACCOUNTING_DESIGN.md). Load the opening position before the test reporting month.

| Event in date order | Expected changes |
|---|---|
| Opening balance | Dr Bank 10,000 / Cr Capital 10,000. Opening cash for the month = 10,000. |
| Issue service invoice | Dr AR 10,500 / Cr Revenue 10,000 / Cr Output VAT 500. |
| Receipt A and allocation | Dr Bank 4,000 / Cr AR 4,000. Invoice residual 6,500. |
| Credit note and allocation | Dr Revenue 1,000 / Dr Output VAT 50 / Cr AR 1,050. Invoice residual 5,450. |
| Receipt B and allocation | Dr Bank 5,450 / Cr AR 5,450. Invoice residual 0. |
| Book supplier bill and partial payment | Dr Project cost 1,000 / Dr Input VAT 50 / Cr AP 1,050, followed by Dr AP 600 / Cr Bank 600. Supplier residual 450. |

**Expected close.** Bank 18,850, AR 0, input VAT 50, AP 450, output VAT 450, capital 10,000, net revenue 9,000, expenses 1,000, profit 8,000. Closing trial balance debit and credit totals each equal 19,900. Balance sheet assets and liabilities plus equity each equal 18,900 with VAT shown gross. Net operating cash inflow is 8,850. Dynamic retained/current earnings yield the same equity after crossing the fiscal-year boundary. The invoice PDF retains original gross 10,500 even after its balance falls to zero.

Close month one, reverse receipt B in month two and rerun both cutoffs. Month one still shows a settled invoice, cash 18,850 and profit 8,000. Month two shows AR 5,450 and cash 13,400 before further activity. Revenue and VAT are untouched by the payment reversal. Use a separate fixture for credit-after-full-payment, unapplied credit/refund and the AED 3,000 deferred advance plus AED 7,000 earned stage.

## Test layers

| Layer | Tool and environment | Required proof |
|---|---|---|
| Domain arithmetic | Pytest exact Decimal fixtures and generated boundary cases | Line rounding, discounts, recoverable fraction, tax schedules, stages with last-fils remainder, cash and journal balance, rejection of overflow/negative input. |
| Persistence and services | Pytest against actual MySQL/InnoDB with intended SQL modes and grants | FK, unique/CHECK, period and seat locks, append-only audit, source uniqueness, transaction rollback, consistent reads and deterministic recovery. |
| API authorization | Pytest through FastAPI's normal routes with sessions and CSRF | Every RBAC matrix row, nested scope, response fields, denied counts, stale ETags, key replay/conflict, date parsing and safe error shapes. |
| Components | Vitest with role-based queries | Line editing, decimal strings, pending/success/error states, keyboard controls, permissions, filter persistence, both themes and zero denominators. |
| End-to-end | Playwright through the local reverse proxy and built SPA | Deep links and login, lead → quote → project → stage invoice → receipt → report, project membership changes, downloads, closed period and logout. |
| Document/export | Fixed font/renderer versions and private test storage | PDF text/amount extraction plus visual proof of A4 overflow, Arabic shaping if enabled, logos and footer. Reopen XLSX to verify rows, numeric totals, dates, scope and inert text fields and exact-text handling above Excel's numeric precision. |
| Operations | Staging topology with synthetic or sanitized approved inputs | Install/upgrade migration, route parity, backup manifests, timed point-in-time restore, rollback and job replay. |

## High-value integration cases

1. **Independent connections.** Synchronize two real DB sessions with a barrier. Post same key/same payload, same key/different payload, different keys/same source, two collections for the last residual, issue one stage twice and create one project twice. Observe one committed outcome, deterministic reuse or conflict, and no orphan journal/number. Force a deadlock and use the bounded whole-command retry.
2. **Close and authority races.** Race closure against backdated invoice, settlement, reconciliation and manual adjustment. Either the action commits before close and is included, or it fails in the closed period. Race finance-seat transfer against posting. Run direct UPDATE/DELETE/INSERT attempts using ordinary app and worker credentials on immutable ledger/audit data. Verify denial.
3. **Historical integrity.** Change client address, tax policy, category, template and project display name after issue. Confirm original PDF hash and posted dimensions. Reject prohibited account reclassification. Backdated settlements must preserve valid residuals at every later effective date. A next-month credit cannot change last month's aging.
4. **Idempotency and failure injection.** Interrupt before commit, after commit before HTTP response, after leasing a job, after writing bytes before metadata commit and after notification insert. Retry. Expect one business record and logical artifact, bounded orphan cleanup and an observable terminal job failure when retries exhaust.
5. **Identity and object scope.** Attempt finance actions as ordinary founder and employee admin. Access an unrelated project's task, attachment, search result, reminder and export. Remove a member after queuing export and before download. Exercise CSRF, unauthorized mass-assignment, password reset replay, session revocation and token-bearing URL redaction.
6. **Workflow edges.** Expired/superseded quote cannot convert, stale draft cannot overwrite, incomplete policy blocks official issue, concurrent accept/issue picks one valid outcome, partial AP/payment reversals balance, imported statement duplicates cannot rematch lines, recurring rule catch-up creates one request per date.
7. **Reports and UI.** Check all R2/R8 measures including daily/weekly reports, loss reasons, no-lead cohort, no assigned costs, a closed project with later billing and month-end dates in Asia/Dubai. Compare report filters, row membership and totals across screen/PDF/XLSX. Test 320/768/1440 px, both themes, reduced motion, 200% zoom, keyboard-only board and palette, screen-reader labels and focus restoration.
8. **Public coexistence.** Use a representative public fixture locally, then real owner-approved routing in staging. Compare public page/API bodies and headers against baseline. ERP API errors remain JSON, only ERP navigation requests get SPA fallback, uploads stay private and hashed assets retain their path through refresh.
9. **Recovery.** Restore DB plus logs and matching file manifests to a chosen UTC instant. Disable outbound delivery, invalidate sessions, verify golden balances and file checksums, re-drive pending jobs once, time the drill and obtain finance sign-off.

## Release evidence

On each change run affected unit, integration and component checks. Before a phase exits, exercise the scenarios in its [acceptance gate](IMPLEMENTATION_ROADMAP.md). Before release run the entire suite on pinned runtime versions, record versions/commit, fixture seed, results, visual proofs, restore time and unresolved defects. Posting, finance isolation, public-route parity, missing financial evidence and failed restore are release blockers. Record noncritical limitations with an owner and agreed disposition. This document defines future tests. No application runtime exists in the inspected workspace.

## Final refinements addendum

The browser runner empties the test schema's finance books before each spec file, so specs are independent and may run in any order or alone. Added coverage: founder onboarding, authorization and retirement (`tests/test_founders.py`, plus the live `scripts/verify_founders.py`), the Documents hub (`tests/test_documents.py`, Documents steps in the billing and workspace specs), Linux PDF launch options and DM Sans embedding (`tests/test_pdf_platform.py`), company profile validation, a Playwright password-change walkthrough, and the searchable pickers inside the existing project, billing and workspace specs.
