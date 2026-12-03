# MASARA OS independent security and financial systems audit

**Production recommendation: NO-GO.** Reviewed on 3 December 2026, Asia/Dubai, at `02c58659729e40b724c06022d7f1912a59ce005d` on `main`. This decision applies to real company books and public ingress, including the proposed `masaraai.com/admin` deployment.

Four active development founders still carry the shared initial-password flag. The runtime database identity can act beyond the authority of an individual founder. Cached documents and a database file grant broad local read and write access. The current books can balance while overstating billings, mishandling advances or changing historical reports. The backup utility provides no demonstrated recovery point for the database and issued PDFs together. Each of these matters independently of the public website's security.

The register contains **15 High, 15 Medium and 3 Low findings**. Severity reflects impact and prerequisites for the proposed four-founder deployment. High findings can compromise founder authority, confidentiality, official records or recovery. Medium findings require narrower conditions or affect specific workflows. Low findings have more limited impact. Informational observations describe positive controls or evidence limits. No Critical finding was established. No evidence of an actual intrusion was obtained. Identifiers below are stable references for founder review.

## Scope and evidence

The checkout initially had a clean worktree. The audit used the actual API handlers, SQLAlchemy queries, eight migrations, stored routines, frontend request and rendering code, scripts, dependency locks, local Git objects, filesystem metadata and runtime database grants. The criteria included `AGENTS.md`, `PROJECT_STATUS.md`, [cleanup evidence](CLEANUP_REPORT.md), the [architecture](SYSTEM_ARCHITECTURE.md), [security design](SECURITY_DESIGN.md), [permission matrix](RBAC_MATRIX.md), [accounting rules](ACCOUNTING_DESIGN.md), [database design](DATABASE_DESIGN.md), [API contract](API_DESIGN.md), [deployment plan](DEPLOYMENT_PLAN.md) and [testing strategy](TESTING_STRATEGY.md). File and line references below are relative to the audited revision.

| Independent check | Actual result |
|---|---|
| Development identity inventory | Aggregate SELECTs inside a read-only loopback transaction found 4 active users, all 4 founders, 4 initial-password flags, 0 active technical administrators, and exactly 1 seat assigned to the designated active founder, Shahin. No founder login or password change was performed. |
| Test database and authority | MySQL 8.0.46, default REPEATABLE READ, Alembic 0008. The test migration identity saw 54 InnoDB tables, 24 triggers and 4 definer routines. The test runtime could see 52 tables. Its grants on users, seat and journal tables were SELECT only. Session DML, settlement INSERT, document DML and EXECUTE on the 4 routines were present. Negotiated SQL session TLS was active. Server-wide secure transport, default table encryption and binlog encryption flags were off. Host-volume encryption was unverified. |
| Synthetic ledger | 4 events, 4 entries, 9 lines, 2 settlements and 5 billing documents. Every event had exactly 1 entry. No entry had fewer than 2 lines or unequal debit and credit totals. Current trial balance, cash flow and AR/AP control tie-outs passed. Two concurrent, separate, read-only InnoDB snapshots returned identical balanced aggregates. This exercises concurrent reads only. |
| Report calculations and exports | All 17 report builders ran on the synthetic database. Every report had AED currency and consistent row widths. All 17 CSVs were generated. All 17 XLSX archives passed ZIP integrity and XML parsing. An independent comparison found AED 3,250.00 displayed as invoiced against AED 2,450.00 incremental amount due, including AED 800.00 applied advance. Historical and period-range defects are detailed below. |
| Existing automated suites | **Pytest 5 passed, 1 warning** in 0.76 s, using a temporary checkout of the checkpoint, synthetic-only runtime settings and no database connection. Cases were the four PDF platform/font tests and the amount-in-words test. **Vitest 23 passed across 4 files** in 2.69 s in a disposable copy with the existing dependencies. An initial run stopped at sandbox config discovery. The isolated rerun passed. |
| HTTP and passwords | In-process FastAPI requests with an inert database dependency returned 404 for four unrelated/unknown paths, 400 for an untrusted Host, 403 for login without a challenge and 403 for a foreign Origin with a challenge. The challenge response was 200 with Secure, HttpOnly, Strict, API-path cookie attributes and no-store. A disposable hash confirmed Argon2id v19, 64 MiB, 3 iterations, parallelism 4 and a 16-byte salt. No returned secret was logged. |
| PDF generation | A synthetic Windows render using the normal Python → Node → Playwright/Edge path produced a 91,709-byte PDF with header, EOF, embedded font and DM Sans markers. The HTML escaped benign angle brackets and an ampersand. The test used the installed frontend Playwright fallback. Linux execution, visual fidelity under Linux and OS-level renderer containment remain unverified. |
| Git and secrets | Scanned 553 local Git blob objects, including objects outside named history. 515 had paths in reachable/reflog traversal. Scanned 11 commit/tag objects separately. No matches for tested private-key headers, common service-token formats or credential-bearing database URLs. No byte-exact blob matches to 13 distinct current local bootstrap, database, signing and synthetic-account secret values. Commit/tag scan compared 9 local values. No suspicious dump/key path matched the filename check, and no Git remote was configured. Values and hashes of secrets were suppressed. This does not cover deleted/pruned objects, external clones, screenshots by OCR, encrypted or compressed embedded content, or all generic/retired passwords. |
| Dependency inventory | Queried OSV for **399 distinct public package/version pairs**, 34 PyPI and 365 npm, including bundled npm entries, both lockfiles and optional platform packages. Four unique advisory IDs matched three npm test-tool packages. No PyPI or dedicated PDF-lock match was returned. All 34 Python pins matched installed versions. 297 frontend lock entries were present and version-matched, 70 absent. The dedicated PDF dependency directory had no installed lock entry. Advisory coverage is separate from binary provenance and OS/browser patching. [OSV query semantics](https://google.github.io/osv.dev/post-v1-querybatch/) |
| Local files and backups | Inspected Windows ACLs and file metadata. Two cached PDFs and the sampled InnoDB system tablespace had broad allow entries. All 10 SQL dumps, totaling 1,986,991 bytes, lacked broad read/write allow entries in the groups inspected. The private directory had protected inheritance and no broad read allow. Backup contents were not opened. |

**Test exclusions.** The standard integration fixture deletes login buckets and sessions before yielding. The finance fixture truncates ledger tables and resets the company profile and seat. The browser runner calls the same reset. These are incompatible with preserving existing database records. The full Pytest and Playwright suites, live founder verification, write races, password recovery, migrations and restoration were therefore not rerun. Earlier cleanup evidence reports 111 Pytest, 23 Vitest and 12 Playwright passes. Only results in the table above are independent runs from this audit. See [tests/conftest.py:15](../tests/conftest.py#L15), [tests/ledger_reset.py:21](../tests/ledger_reset.py#L21), [scripts/browser_tests.py:27](../scripts/browser_tests.py#L27) and [docs/CLEANUP_REPORT.md:52](../docs/CLEANUP_REPORT.md#L52).

## High findings

### H01 · Shared credentials confer ordinary founder authority before rotation

**Evidence and impact.** [backend/seed.py:49](../backend/seed.py#L49) gives newly provisioned founders separate hashes of one shared secret. [backend/main.py:75](../backend/main.py#L75) establishes an ordinary session, and [backend/security.py:108](../backend/security.py#L108) grants the finance capability from the holder ID without a first-use restriction. The read-only development inventory confirmed all four initial flags, including the seat holder. Anyone entrusted with the bootstrap password shares access to identities carrying it, including financial approval and the ability to change the claimed account's password. Audit attribution cannot distinguish those people.

**Recommended fix.** Provision individual expiring activation credentials. Restrict a first-use session to activation, revoke outstanding bootstrap sessions at cutover and verify four independently activated founders before permitting financial actions.

### H02 · Preflight does not verify the approved founder roster or designated identity

**Evidence and impact.** [scripts/preflight.py:21](../scripts/preflight.py#L21) checks initial flags and administrators. At [scripts/preflight.py:25](../scripts/preflight.py#L25) it selects the holder's email but checks only active and founder status. It never compares the email to the designated holder or checks the complete approved active set. The singleton constraint at [backend/schema.py:32](../backend/schema.py#L32) prevents a second seat but cannot enforce which founder owns it. Today's assignment was correct. A future wrong holder or unexpected active user could pass this release gate.

**Recommended fix.** Check the exact approved active roster, founder flags and designated holder against a custodian-controlled manifest. Require this check at promotion and before enabling writes. Exercise missing, extra and substituted identities in disposable tests.

### H03 · Runtime database credentials cross identity and posting boundaries

**Evidence and impact.** Live test grants match [scripts/local.py:180](../scripts/local.py#L180), [scripts/local.py:225](../scripts/local.py#L225) and [scripts/local.py:248](../scripts/local.py#L248). The runtime can read password verifiers and manage session rows. The password routine accepts the stored verifier as its comparison value ([migrations/versions/0008_founder_accounts.py:24](../migrations/versions/0008_founder_accounts.py#L24)). Posting takes the actor from the runtime-created event, and closing accepts the actor and checks JSON from its caller ([migrations/versions/0006_finance.py:86](../migrations/versions/0006_finance.py#L86), [migrations/versions/0006_finance.py:140](../migrations/versions/0006_finance.py#L140)). Runtime can also insert settlements directly. Compromise of this SQL principal would permit identity impersonation or false financial attribution without an active founder's approval. Normal HTTP routes have additional seat and CSRF checks.

**Recommended fix.** Separate authentication, business API, reporting, rendering and financial command identities. Bind sensitive routines to a verified actor and fresh authority evidence outside caller-controlled business fields. Enforce holder, period, source and allocation rules at the privileged boundary, and restrict direct table writes accordingly. Recheck grants after upgrades, including removal of obsolete permissions.

### H04 · Cached financial documents and database storage have broad local ACLs

**Evidence and impact.** [scripts/local.py:25](../scripts/local.py#L25) locates the data directory beside the private directory. The explicit ACL at [scripts/local.py:38](../scripts/local.py#L38) targets only the latter. [backend/billing.py:604](../backend/billing.py#L604) creates the PDF directory under inherited permissions. Windows ACL inspection found broad read-data and write-data allow entries on **2/2 PDFs and 1/1 sampled InnoDB tablespace**, with no broad deny on those files for the groups inspected. This exposes cached invoices and creates a local tampering and offline database-access risk. Effective access still depends on the principal, ancestor permissions, file locking and disk protections. No alternate user opened or modified any file.

**Recommended fix.** Give the database service exclusive access to its data directory. Give the ERP service access only to its own private document store. Set restrictive ACLs at creation, backfill existing files and verify effective access with a separate low-privilege identity.

### H05 · There is no demonstrated recoverable, encrypted ERP backup

**Evidence and impact.** [scripts/backup.py:24](../scripts/backup.py#L24) dumps each schema separately to local SQL files using migration credentials. At [scripts/backup.py:29](../scripts/backup.py#L29) it requests a consistent dump, routines and triggers. It prints the child status and can exit successfully after a dump failure. There is no encryption step, immutable off-host transfer, log-position and document manifest, or restore verification in this utility. Database-resident upload bytes fall within the dump scope. Cached issued PDFs at [backend/billing.py:598](../backend/billing.py#L598) are outside it. Ten local dumps prove local output exists. They establish neither a restorable recovery point nor recovery time following host loss.

**Recommended fix.** Fail the job on any component failure. Use separate backup credentials, encrypted off-host versioned storage and separately held recovery keys. Pair SQL/log positions with original evidence, document hashes and release assets. Restore to an isolated host, revoke restored sessions/tokens, reconcile balances, documents and sequences, and record measured RPO/RTO against founder-approved targets. [Recovery requirements](DEPLOYMENT_PLAN.md#backups-and-disaster-recovery)

### H06 · Public-site scripts would share the finance founder's browser authority

**Evidence and impact.** The proposed website and ERP share scheme, host and port. The session cookie is host-only and API-path scoped ([backend/main.py:35](../backend/main.py#L35)), and the authenticated identity response supplies the CSRF token ([backend/main.py:100](../backend/main.py#L100), [backend/security.py:122](../backend/security.py#L122)). A public-origin script executing in a signed-in founder's browser has same-origin access to ERP responses and can initiate operations with that founder's permissions. A sufficiently scoped service worker also affects this trust decision. HttpOnly protects the raw cookie and CSRF resists foreign origins. Neither provides isolation between two paths of the same origin. Local route tests passed. Public scripts, worker scopes, edge rewrites and CDN behavior were outside the inspected environment. [HTML origin model](https://html.spec.whatwg.org/multipage/browsers.html#origin)

**Recommended fix.** Seek founder and website-owner approval for a dedicated ERP origin with host-only cookies, its own CSP and no credentialed public-site CORS. If path hosting remains mandatory, inventory scripts, tags, injection surfaces and workers, validate routing/cache behavior in staging, require fresh authentication for sensitive actions, and record explicit acceptance of the residual shared-origin risk.

### H07 · PDF renderer containment is weaker than its tests imply

**Evidence and impact.** [scripts/print_pdf.mjs:17](../scripts/print_pdf.mjs#L17) builds an argument list without enabling Playwright's `chromiumSandbox`. The installed library adds the no-sandbox argument when this option is absent (`frontend/node_modules/playwright-core/lib/coreBundle.js:45187`, resolved at [frontend/package-lock.json:4392](../frontend/package-lock.json#L4392)). [tests/test_pdf_platform.py:24](../tests/test_pdf_platform.py#L24) inspects the wrapper's arguments. It passed even though the browser library disables the sandbox by default. At [scripts/print_pdf.mjs:51](../scripts/print_pdf.mjs#L51) the browser navigates to a local file with no request-deny policy. [backend/docrender.py:317](../backend/docrender.py#L317) starts the child under the service identity. Escaped templates and embedded assets reduce input exposure. A browser defect or a future unsafe template would nevertheless have access to a process with excessive local capabilities. [Playwright launch options](https://playwright.dev/docs/api/class-browsertype#browser-type-launch-option-chromium-sandbox)

**Recommended fix.** Enable and verify actual Chromium sandboxing on the target host. Use a dedicated unprivileged renderer with no database secrets, outbound network or application data mounts, an allowlist of packaged resources, a bounded queue and OS-enforced resource limits. Test the effective browser command and denied access under that identity.

### H08 · Distinct requests can post the same economic event twice

**Evidence and impact.** The UUID command key at [backend/crm.py:125](../backend/crm.py#L125) correctly handles same-key retries. A payment reference is optional at [backend/billing_models.py:90](../backend/billing_models.py#L90). Without one, [backend/billing.py:1034](../backend/billing.py#L1034) derives uniqueness from a newly generated receipt number. Income and expense paths also allow an empty business key ([backend/finance.py:255](../backend/finance.py#L255), [backend/finance.py:315](../backend/finance.py#L315), [backend/ledger.py:249](../backend/ledger.py#L249)). The finance and billing frontend clients generate fresh POST keys by default ([frontend/src/billing/api.ts:10](../frontend/src/billing/api.ts#L10), [frontend/src/finance/api.ts:18](../frontend/src/finance/api.ts#L18)). A fresh submission of the same bank transaction, supplier bill or voucher can therefore pass serialization and produce another balanced posting. A distinct generated number identifies the second posting without proving a second payment.

**Recommended fix.** Require a durable external reference or separately controlled voucher appropriate to each transaction and enforce its uniqueness at the database boundary across entry channels. Preserve the same command key on an indeterminate retry. Test concurrent submissions with both matching and different command keys.

### H09 · Contract revisions and final invoicing lack a family-wide billing ceiling

**Evidence and impact.** [backend/billing.py:916](../backend/billing.py#L916) checks whether a final invoice already exists but applies the agreed remaining-value ceiling only to non-final invoices. [backend/billing.py:923](../backend/billing.py#L923) calculates earned revenue from the final draft total. A final can therefore exceed the accepted contract. A second gap spans draft creation, acceptance and issue. [backend/billing.py:865](../backend/billing.py#L865) permits a revision draft while the original is issued. Acceptance records a decision on that row alone ([backend/billing.py:814](../backend/billing.py#L814)). Later issue supersedes only rows still marked issued ([backend/billing.py:756](../backend/billing.py#L756)), so a pending draft can become another offer after the original is accepted. Billing uses the individual parent revision at [backend/billing.py:245](../backend/billing.py#L245). Separate accepted revisions can acquire independent billing limits.

**Recommended fix.** Lock the quotation family for decisions and issue. Require one binding accepted agreement, freeze authorized stage allocations, invalidate outstanding drafts on acceptance and link separately approved scope changes explicitly. Bound the final to the accepted amount less prior billing and enforce unique stage consumption.

### H10 · An advance can be credited after its liability has been recognized

**Evidence and impact.** [backend/billing.py:1129](../backend/billing.py#L1129) caps an advance credit using original invoice total less previous credit notes. [backend/billing.py:1135](../backend/billing.py#L1135) always debits the advances liability for that credit. It does not check how much of that particular liability was already released. Recognition checks customer-wide availability at [backend/finance.py:484](../backend/finance.py#L484), and invoice application uses the same pool at [backend/billing.py:274](../backend/billing.py#L274). A fully earned AED 100 advance could consequently generate a further AED 100 liability debit on crediting the original advance. Customer, project, liability and revenue reporting can be wrong even though debits equal credits.

**Recommended fix.** Track each advance's originating line, effective date, applications, credits and earnings releases. Limit debits to that source's residual at the posting date. For earned amounts require a linked, approved revenue correction. Test multiple projects, backdating and credits after full and partial recognition.

### H11 · As-of balances and backdated allocations use present-day residuals

**Evidence and impact.** [backend/ledger.py:531](../backend/ledger.py#L531) builds open items using all entries and allocations. At [backend/ledger.py:583](../backend/ledger.py#L583) the as-of date determines the ageing bucket only. [backend/billing.py:230](../backend/billing.py#L230) and [backend/reports.py:146](../backend/reports.py#L146) similarly use current residuals/status for historical invoice queries. The read-only invoice helper returned **2 invoices** for 1 January 2000. An independent dated SQL count returned **0**. The sample had no open residual at the time of review. The observed discrepancy was in row selection. Later payments, voids and reversals can change earlier results. The advertised report tie-out at [backend/reports.py:338](../backend/reports.py#L338) derives “other” by subtraction and then adds it back. It can show success without independently checking the control-account balance.

On writes, [backend/ledger.py:497](../backend/ledger.py#L497) checks today's residual only. A later compensation can free capacity today that was already allocated at an earlier date. [backend/ledger.py:516](../backend/ledger.py#L516) also permits a stand-alone compensating allocation after today if it follows its original. Both can distort dated balances.

**Recommended fix.** Apply the cutoff separately to entries, document lifecycle events, allocations, compensations and reversals. Check backdated allocations at every intervening effective date, disallow future compensations, and reconcile against an independent dated GL query. Retain multi-period fixtures with partial payment, reversal and reallocation.

### H12 · A period can close with unfinished bank reconciliation

**Evidence and impact.** [backend/finance.py:1279](../backend/finance.py#L1279) checks AR/AP at today instead of period end. An unfinished bank statement generates only a warning ([backend/finance.py:1287](../backend/finance.py#L1287)). The close procedure verifies chronology, then stores the supplied checks ([migrations/versions/0006_finance.py:130](../migrations/versions/0006_finance.py#L130)). Statement import, match, release and finalization validate statement status and dates without checking the accounting period ([backend/finance.py:1073](../backend/finance.py#L1073), [backend/finance.py:1189](../backend/finance.py#L1189), [backend/finance.py:1234](../backend/finance.py#L1234), [backend/finance.py:1247](../backend/finance.py#L1247)). The journal gateway does reject postings to closed periods. Reconciliation evidence for a closed month can still change, and the close record may certify the wrong cutoff.

**Recommended fix.** Compute independent control totals at month end. Enforce bank reconciliation and approved dispositions before closing. Bind bank changes to open periods and route corrections to an open-period adjustment retaining the original match. Retest close/post, close/match and close/import races on disposable InnoDB.

### H13 · Finance reports overstate incremental billings and misstate selected date ranges

**Evidence and impact.** [backend/reports.py:124](../backend/reports.py#L124) sums invoice face totals, and [backend/reports.py:167](../backend/reports.py#L167) labels the result “Billed in the period.” Final invoices repeat the contract value before deducting prior billings/advances ([backend/billing.py:923](../backend/billing.py#L923)). On the extant test ledger the report displayed **AED 3,250.00 invoiced**, with **AED 2,450.00 incremental amount due**, **AED 2,450.00 revenue** and **AED 2,450.00 cash received**. The AED 800 advance explains the billing discrepancy. A previous test explicitly expects the face-value convention ([tests/test_reports.py:71](../tests/test_reports.py#L71)).

The monthly report has an independent range error. [backend/reports.py:111](../backend/reports.py#L111) starts at the first of the month and silently stops after 24 buckets, while [backend/reports.py:489](../backend/reports.py#L489) accepts about ten years. Direct checks showed a request starting 15 November 2026 began counting from 1 November. A request ending 31 December 2025 after three calendar years stopped counting at 31 December 2024.

**Recommended fix.** Agree definitions for contract face value, incremental billing, cash, applied advances and revenue. Expose each separately and reconcile incremental billing to issued AR movements. Clip the first and last month to the requested dates. Process the full accepted range or reject an unsupported range explicitly.

### H14 · Official issue has no statutory, tax-policy or opening-readiness gate

**Evidence and impact.** The initial company profile has blank statutory, contact and banking fields at [migrations/versions/0007_billing.py:56](../migrations/versions/0007_billing.py#L56). [backend/billing.py:905](../backend/billing.py#L905) reads a profile and continues through to posting without requiring an approved effective tax policy, cutover, required statutory data or opening balances. [backend/finance.py:141](../backend/finance.py#L141) deliberately leaves the VAT accounts inactive. [scripts/preflight.py:19](../scripts/preflight.py#L19) checks identity conditions only. Official-looking documents and books could be created with an unconfirmed treatment or cutover. This is a control gap regardless of the company's eventual registration status.

**Recommended fix.** Keep real issuance and posting locked until the finance founder and adviser approve the applicable policy and statutory data, and finance reconciles opening balances. Snapshot the approved policy version and treatment on official sources. Test both explicitly approved unregistered treatment and any registered treatment the business actually needs. [Decision owners D2 and D3](PRODUCT_REQUIREMENTS.md)

### H15 · The verified database release has reached end of life

**Evidence and impact.** [README.md:29](../README.md#L29) selects MySQL 8.0 and [scripts/local.py:112](../scripts/local.py#L112) falls back to its Windows installation. The live test service returned **8.0.46**, which Oracle identifies as the final 8.0 release. Promoting this baseline would put the authoritative ledger on an end-of-life branch. A separate vendor patch entitlement or managed-service backport has not been established. [Oracle MySQL 8.0 release notes](https://dev.mysql.com/doc/relnotes/mysql/8.0/en/)

**Recommended fix.** Select a supported InnoDB release with the hosting owner. Re-run migrations, definer grants, trigger/period guards, concurrency tests, backup restoration and numerical reconciliation on that exact release before accepting production data.

## Medium findings

### M01 · Finance uploads consume resources before authorization

**Affected source.** [backend/finance.py:983](../backend/finance.py#L983), [backend/finance.py:989](../backend/finance.py#L989), [backend/finance.py:1011](../backend/finance.py#L1011), [backend/crm_files.py:49](../backend/crm_files.py#L49).

**Evidence and impact.** Both finance upload handlers consume up to 1 MiB and invoke validation before the transaction checks identity, CSRF or parent authority. Eligible binary input can consume a scanner process and temporary storage from an anonymous request. CRM and project handlers authenticate earlier but retain the global CRM write lock while streaming and scanning ([backend/crm.py:62](../backend/crm.py#L62), [backend/projects.py:865](../backend/projects.py#L865)). No flood was run.

**Recommended fix.** Authenticate, authorize the parent and enforce ingress limits before scanning. Quarantine with a bounded scanner queue outside business locks and recheck the parent and state before publication.

### M02 · Linux upload and production configuration are incomplete

**Affected source.** [backend/crm_files.py:41](../backend/crm_files.py#L41), [backend/crm_files.py:61](../backend/crm_files.py#L61), [backend/config.py:11](../backend/config.py#L11), [backend/main.py:33](../backend/main.py#L33), [scripts/serve.py:21](../scripts/serve.py#L21).

**Evidence and impact.** The validator selects Windows Defender and uses a Windows-only subprocess constant. Binary uploads on Linux can fail during argument construction without reaching the intended scanner-unavailable handling. The app accepts development/test environments, fixes the origin and DB host to loopback and serves a local TLS certificate. There was no tracked production edge or Compose manifest to validate.

**Recommended fix.** Provide a fail-closed Linux scanner adapter and a separately reviewed deployment profile. Test positive/negative scanner verdicts, outage handling, trusted hosts and proxy addresses, TLS, file permissions, renderer, route boundaries and body limits on the intended Linux host.

### M03 · PDF cache and evidence reads do not consistently verify the bytes returned

**Affected source.** [backend/billing.py:58](../backend/billing.py#L58), [backend/billing.py:599](../backend/billing.py#L599), [backend/finance.py:1039](../backend/finance.py#L1039), [backend/crm.py:989](../backend/crm.py#L989), [backend/projects.py:869](../backend/projects.py#L869).

**Evidence and impact.** Both schemas share a numeric-ID PDF cache. The handler hashes one read and serves a second read. Publication overwrites a regular path without atomic replacement. A mismatch with an existing digest returns newly rendered bytes without confirming they match that digest. Concurrent writes across environments could substitute bytes between verification and response. Finance uploads store a digest but downloads do not verify it. CRM/project creation does not retain an evidence digest.

**Recommended fix.** Separate stores per environment, address immutable objects by digest, publish atomically, and serve the exact verified buffer. Quarantine mismatches, audit recovery and keep a separate policy for derivatives. Record and verify original attachment digests.

### M04 · Issued-document triggers leave lifecycle and relationship gaps

**Affected source.** [migrations/versions/0007_billing.py:38](../migrations/versions/0007_billing.py#L38), [migrations/versions/0007_billing.py:70](../migrations/versions/0007_billing.py#L70), [migrations/versions/0007_billing.py:74](../migrations/versions/0007_billing.py#L74), [scripts/local.py:238](../scripts/local.py#L238).

**Evidence and impact.** The update trigger protects named financial fields but does not enforce legal status transitions or protect all links. Deletion and detail-line guards depend on the parent's current status. The line-update trigger checks the old parent only. The runtime holds document/header and line DML. An unintended privileged application write can weaken the database's immutability protection independently of normal HTTP validation.

**Recommended fix.** Enforce an explicit lifecycle in narrow routines, make sealed content and original parentage immutable independently of a mutable status, check both parents on line updates, and remove broad DML rights on sealed records.

### M05 · Password change leaves outstanding recovery authority in place

**Affected source.** [migrations/versions/0008_founder_accounts.py:27](../migrations/versions/0008_founder_accounts.py#L27), [migrations/versions/0002_recovery.py:28](../migrations/versions/0002_recovery.py#L28), [backend/recovery.py:33](../backend/recovery.py#L33), [backend/main.py:131](../backend/main.py#L131).

**Evidence and impact.** Changing a password revokes other sessions but leaves previously issued reset tokens usable until expiry. Redemption is single-use and revokes sessions, but leaves the initial flag untouched. Change and reset use different policy checks. The shipped operator CLI accepts only synthetic addresses. Real founder recovery and secure handoff were unverified.

**Recommended fix.** Bind tokens to a credential epoch, invalidate outstanding recovery on every credential change, and rotate the kept session. Use one policy validator, including a check against the bootstrap credential, on both flows. Exercise a founder-specific custodian recovery drill using a disposable identity.

### M06 · Sensitive finance actions lack recent authentication

**Affected source.** [backend/schema.py:38](../backend/schema.py#L38), [backend/security.py:96](../backend/security.py#L96), [backend/finance.py:74](../backend/finance.py#L74).

**Evidence and impact.** A session tracks creation and last use. It has no recent-verification timestamp, MFA assurance or pending-auth state. An ordinary session still within the idle/absolute thresholds can update payment details, post or close without new verification. This increases the impact of an unattended or compromised founder browser.

**Recommended fix.** Require recent verification for bank-detail changes, posting, closing and recovery. Implement distinct pending/authenticated states and secure enrollment/recovery before enabling a second factor. [Security design](SECURITY_DESIGN.md#sessions-credentials-and-recovery)

### M07 · Audit evidence lacks context and denials can grow it without bound

**Affected source.** [backend/schema.py:46](../backend/schema.py#L46), [backend/security.py:97](../backend/security.py#L97), [backend/security.py:104](../backend/security.py#L104), [backend/crm.py:998](../backend/crm.py#L998).

**Evidence and impact.** The central record captures actor, action and time only. Several domains add richer events, but CRM attachment download lacks a download event and finance file download records no target ID. An unauthenticated protected request commits a denial record. The fixed-window login limiter does not cover these denials. This impairs investigation and creates database-write/storage pressure independently of login attempts.

**Recommended fix.** Record target, correlation ID, outcome and safe changes or reasons for sensitive actions. Add bounded denial telemetry, ingress quotas, retention, alerting and off-host tamper-evident checkpoints.

### M08 · Report and PDF requests retain database and worker capacity

**Affected source.** [backend/documents.py:183](../backend/documents.py#L183), [backend/projects.py:1177](../backend/projects.py#L1177), [backend/finance.py:59](../backend/finance.py#L59), [backend/docrender.py:313](../backend/docrender.py#L313).

**Evidence and impact.** The document hub builds and sorts source collections before slicing for a page. On the small test set weekly productivity used 175 SQL statements and project profitability 99. Authenticated reads lock/touch the session. PDF requests hold a database transaction while waiting on a per-process two-slot semaphore or a browser with a 90-second child timeout. Queue wait has no explicit deadline.

**Recommended fix.** Push filtering, ordering and pagination into SQL. Batch group aggregates. Copy an authorized immutable render input, release the transaction before waiting, bound queue time and size across workers, and measure p95 latency, memory, connections and scanner/renderer concurrency on representative volumes.

### M09 · Preview and export do not share an immutable report snapshot

**Affected source.** [backend/reports.py:511](../backend/reports.py#L511), [backend/reports.py:603](../backend/reports.py#L603), [backend/reports.py:568](../backend/reports.py#L568).

**Evidence and impact.** Export reruns the query in a new request. Entries committed after preview may silently alter the founder's exported totals. XLSX emits any matching decimal string as a numeric cell without checking significant digits. [migrations/finance_v6.py:32](../migrations/finance_v6.py#L32) supports 18-digit DECIMAL values. Large totals can lose fils when a spreadsheet interprets them. ZIP/XML checks passed but do not test spreadsheet precision.

**Recommended fix.** Issue a scoped report snapshot ID with filters, cutoff, immutable rows and totals. Authorize every download. Store amounts beyond spreadsheet-safe precision as explicitly labeled exact text and test boundary amounts in a spreadsheet reader.

### M10 · Confirmed subscription expenses are labeled as cash payments

**Affected source.** [backend/finance.py:929](../backend/finance.py#L929), [backend/finance.py:940](../backend/finance.py#L940), [backend/finance.py:1482](../backend/finance.py#L1482), [backend/reports.py:436](../backend/reports.py#L436).

**Evidence and impact.** The “paid” count, total and most recent date sum linked expense events. An approved renewal can become a payable before any cash leaves the bank. A payable can therefore appear paid in full even when nothing or only part has been settled. Scheduled reminders themselves do not post a journal.

**Recommended fix.** Display estimated renewals, posted expenses, open payables and actual cash settlements separately. Derive paid amounts and dates from the linked cash lines and effective settlements, including partial payments and reversals.

### M11 · Known advisories affect the frontend test toolchain

**Affected source.** [frontend/package-lock.json:2619](../frontend/package-lock.json#L2619), [frontend/package-lock.json:4884](../frontend/package-lock.json#L4884), [frontend/package-lock.json:5201](../frontend/package-lock.json#L5201).

**Evidence and impact.** OSV matched Vitest and its mocker 3.2.7 for file disclosure, the mocker for script injection, and Tinypool 1.1.1 for two worker-code-execution gadgets. The Tinypool advisories have Critical upstream severity and require a separate prototype-pollution prerequisite. The mocker problems concern reachable mock-server functionality. This project runs local Vitest tests. Reachability from the shipped ERP was not established. [Vitest disclosure](https://github.com/vitest-dev/vitest/security/advisories/GHSA-82fw-gwwq-j7x9) · [Mocker injection](https://github.com/vitest-dev/vitest/security/advisories/GHSA-qxg6-89mg-rqv8) · [Tinypool worker options](https://osv.dev/vulnerability/GHSA-5gmw-xhrv-c9v3) · [Tinypool task options](https://osv.dev/vulnerability/GHSA-85c8-ppgw-ccpr)

**Recommended fix.** Upgrade to jointly compatible fixed releases, rerun the complete lockfile scan and test suite, and keep test/dev-server tooling out of production images. Run CI without ERP credentials.

### M12 · Production lacks a supported, verified runtime baseline

**Affected source.** [README.md:29](../README.md#L29), [backend/docrender.py:309](../backend/docrender.py#L309), [scripts/print_pdf.mjs:32](../scripts/print_pdf.mjs#L32), [tools/pdf/package-lock.json:12](../tools/pdf/package-lock.json#L12).

**Evidence and impact.** The sampled Node runtime was 24.11.1, earlier than subsequent Node 24 security releases. The renderer discovers its browser and can load frontend dependencies as a fallback. Individual Node advisory reachability and the Linux browser/native dependency inventory were unverified. The Python lock was version matched but does not record package artifact hashes. [Node security releases](https://nodejs.org/en/blog/vulnerability/november-2026-security-releases/)

**Recommended fix.** Build and attest a release using supported, patched OS, Node, Python, browser and database binaries. Lock and verify artifact digests, run OS and application advisory scans, and validate the renderer using only the production dependency set.

### M13 · Middleware replaces the document-specific CSP

**Affected source.** [backend/billing.py:59](../backend/billing.py#L59), [backend/billing.py:555](../backend/billing.py#L555), [backend/main.py:47](../backend/main.py#L47), [frontend/src/billing/Billing.tsx:562](../frontend/src/billing/Billing.tsx#L562).

**Evidence and impact.** The preview supplies a restrictive standalone document policy. A direct middleware check found the final policy replaced it and allowed same-origin scripts. The app-wide frame restriction and omission of a data-font rule also conflict with embedded document display. Templates escape user text and the frontend sets an empty iframe sandbox. No executable injection was demonstrated.

**Recommended fix.** Apply route-specific CSPs without overwriting stricter policies. Permit only packaged images/fonts and the required ERP framing for previews. Keep inline scripts disabled and verify actual response headers and embedding in a browser.

### M14 · Finance seat succession is not synchronized with the posting lock

**Affected source.** [backend/finance.py:79](../backend/finance.py#L79), [backend/seed.py:59](../backend/seed.py#L59), [migrations/versions/0006_finance.py:86](../migrations/versions/0006_finance.py#L86).

**Evidence and impact.** Financial commands serialize on `finance_lock`, then read the seat without a locking read on the seat itself. Onboarding sets the seat without explicitly taking that finance lock. An out-of-band reassignment need not share the posting serialization protocol. Whether a particular interleaving commits depends on the other locks and writer. No live reassignment or race was performed.

**Recommended fix.** Have authorized succession and posting acquire the same seat lock first in a consistent order. Recheck authority and revoke affected sessions as part of succession. Test the interleavings, retries and audit outcomes in a disposable database.

### M15 · Billing permits unrelated project and customer references

**Affected source.** [backend/billing.py:183](../backend/billing.py#L183), [backend/billing.py:628](../backend/billing.py#L628), [backend/billing.py:353](../backend/billing.py#L353), [backend/billing.py:946](../backend/billing.py#L946).

**Evidence and impact.** Draft validation checks that the project and client each exist. A parent quotation is checked against the client, but there is no corresponding project/client relationship check. The project is used to dimension the journal and its name can be frozen into the client-facing invoice. A selection error can misattribute profit or disclose another client's project name. Company-wide founder access makes this a document integrity and confidentiality issue.

**Recommended fix.** Resolve links from the authorized commercial source or validate their relationship before saving and again at issue. Permit and audit an explicit exception only if cross-client attribution is an approved business case.


## Low findings

### L01 · Quotation revision permissions have conflicting definitions

**Affected source.** [backend/billing.py:882](../backend/billing.py#L882), [docs/RBAC_MATRIX.md:20](../docs/RBAC_MATRIX.md#L20), [docs/RBAC_MATRIX.md:59](../docs/RBAC_MATRIX.md#L59).

**Evidence and impact.** Any founder can create the draft of the next revision. The earlier matrix and API draft language allow this interpretation, while the Phase 5 matrix reserves “revise quotation” to finance. The implementation still requires the seat to issue. The ambiguity affects who may initiate a revision and reserve its pending slot.

**Recommended fix.** Have the founder decision owner distinguish copying a draft from revising an issued agreement. Align both matrix entries, API behavior, UI and negative permission tests.

### L02 · Proxy deployment can turn login throttling into a shared lockout

**Affected source.** [backend/security.py:59](../backend/security.py#L59), [scripts/serve.py:23](../scripts/serve.py#L23), [backend/main.py:115](../backend/main.py#L115).

**Evidence and impact.** The limiter counts the transport peer and normalized identity in fixed ten-minute buckets. The launcher disables proxy headers. Behind a shared reverse proxy the host bucket can cover all founders, and reset throttling also derives its key from that peer. Repeated failures can temporarily deny legitimate access.

**Recommended fix.** Rate-limit at the edge and application using a validated forwarding chain, bounded account and address controls, and monitored cooldowns. Test multiple founders behind the same NAT and reject untrusted forwarding headers.

### L03 · A finance read creates renewal records

**Affected source.** [backend/finance.py:1497](../backend/finance.py#L1497), [backend/finance.py:1441](../backend/finance.py#L1441), [backend/finance.py:66](../backend/finance.py#L66).

**Evidence and impact.** Listing subscriptions synchronizes reminders during GET. A read-only founder can cause persistent reminder creation through a read path. Inserts are deduplicated and carry no expense or journal, but notification timing depends on read traffic and GET can do unexpected write work.

**Recommended fix.** Compute notices without writes or persist them through a dedicated idempotent scheduler with restricted privileges. Keep scheduled renewal estimates separate from approvals and postings.


## Informational observations and remaining verification

- **SQL injection, XSS and CSRF.** Reviewed request-facing queries use SQLAlchemy expressions or bound parameters, including the recovery procedure call at [backend/main.py:117](../backend/main.py#L117) and search at [backend/reports.py:755](../backend/reports.py#L755). Interpolated administrative table names inspected in grant/reset scripts come from fixed program lists. React renders text, CRM/finance CSV paths neutralize formula-leading text, XLSX text uses escaped inline strings and PDF templates escape text at [backend/docrender.py:31](../backend/docrender.py#L31). No user-input-to-raw-SQL or executable HTML path was identified in the reviewed paths. Host checks, signed challenges, session-bound CSRF, no-store and no public signup were present. Resource limits, effective edge headers, request-body logging/redaction and same-origin risks still require production-equivalent verification.
- **Object and role scope.** Company-wide founder access to CRM/projects is intentional. The central finance reader requires founder status. Non-seat claim commands enforce claimant ownership and state, private draft file downloads recheck the parent, and finance/global search omit another founder's draft claims ([backend/finance.py:839](../backend/finance.py#L839), [backend/finance.py:1034](../backend/finance.py#L1034), [backend/reports.py:791](../backend/reports.py#L791)). No cross-founder private-claim IDOR was established. Recheck create, edit, list, direct lookup, search, export, download and retries for all roles on a disposable schema before release. The current deployment account list has no technical admin.
- **Financial controls that passed review.** AED inputs use decimal strings and explicit half-up rounding ([backend/finance_models.py:13](../backend/finance_models.py#L13), [backend/ledger.py:68](../backend/ledger.py#L68)). The normal finance writer checks identity, takes a global write lock, rechecks the seat, commits once and retries MySQL errors 1205/1213 up to three attempts ([backend/finance.py:69](../backend/finance.py#L69)). The posting routine locks the relevant period and checks balanced lines, and a unique journal/event link prevents two journals for one event ([migrations/versions/0006_finance.py:93](../migrations/versions/0006_finance.py#L93), [migrations/finance_v6.py:267](../migrations/finance_v6.py#L267)). H08–H14 address economic events and cutoffs that balance checks cannot validate.
- **Credential exposure and operations.** The scan found no matching credential in local Git content. The private configuration remains high-value, including migration and root credentials available to the workspace custodian. Effective production separation between ERP, public-site, backup and renderer identities, stable secret delivery/rotation, central log redaction, alert delivery and secret-free build artifacts remain unverified. The proposed off-server recovery and key custody have no independent drill evidence in this audit.
- **Production topology.** Public services were outside scope. Ownership of `/admin` and `/api/erp/v1`, existing public routes, TLS and CDN cache behavior, worker scope, third-party scripts, Linux resource limits, rollback and public-site database isolation require staging evidence from the hosting owner. Four local 404 responses establish application route boundaries only. The Windows PDF smoke test establishes neither Linux operation nor workload capacity.

## Conditions for reconsidering production

| Decision owner | Evidence required for a new decision |
|---|---|
| Founders and identity custodian | Independently activated accounts, exact roster/seat checks, tested session revocation and founder recovery, enforced recent authentication and audited succession. |
| Finance founder and accountant/adviser | Approved statutory and tax policy, signed cutover/opening balances, correct incremental billing, source-specific advances and credits, dated AR/AP reconciliation, immutable closes and independently reproduced multi-period golden results. |
| Engineering and database owner | Remediation and retest of the High findings. A full isolated InnoDB write/concurrency suite and browser suite on the selected supported release, including duplicate business references, close races, scope boundaries and rollback. Record disposition and acceptance of residual Medium/Low risks. |
| Hosting and recovery owners | Approved browser-origin decision and public-route baseline, least-privilege service identities and storage ACLs, contained Linux renderer and scanner, measured capacity and alerting, encrypted off-host backups and a successful timed restore with reconciled SQL and files. |

This report is the only permanent audit deliverable. Application code, configurations, migrations, database records and founder credentials were preserved. No dependency installation, deployment, production access or Git commit occurred. Remediation and Phase 7 await founder approval.
