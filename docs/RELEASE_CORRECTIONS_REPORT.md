# Release corrections · 4 December 2026

**Ready for founder review. Production remains NO-GO.** The nine reported failures were reproduced on revision 0011 before correction. Revision 0012 addresses them, the local gaps in all ten partial findings, and the Dubai reporting date. Verification used disposable MySQL 8.0.46 InnoDB books. [Independent baseline at 8553769](RULE_VERIFICATION_REPORT.md)

## Failed workflows

| Finding | Before correction | Verified result |
|---|---|---|
| R01 · Quotation ceiling | A backdated final and later advance billed AED 1,300 against AED 1,000. | Issue checks family revenue and remaining family advances at every affected date. The backdated final returns 409. Credits, reversals and unrelated deposits are covered. |
| R21 · Duplicate cash | Billing and Finance both accepted an AED 45 deposit when only one supplied the bank reference. | Both entry orders reject the repeat. A reversal releases capacity from its effective date. |
| R22 · Period close | A first open statement with AED 25 unmatched allowed close before the first bank posting. | The API and database require coverage from the first bank entry or statement. Tests cover gaps, unmatched activity and a successful close. |
| R23 · Historical reporting | Archiving a project removed AED 85 from its earlier report. At Dubai midnight the Finance screen selected yesterday in UTC. | The historical total survives archive. Both founder roles passed browser checks at 00:01 Dubai. Report, close and prepaid defaults use Dubai dates. |
| R24 · Production books | A policy reference and date allowed ordinary posting with zero opening events and no reconciliation. | Ordinary posting requires a finance-founder approval tied to the profile and opening ledger. Explicit zero openings are supported. A profile change, opening or reversal invalidates the prior review. |
| R34 · Project ownership | Coordinated quote issue and project reassignment both succeeded for different clients. | Both acquire the project lock. Issue succeeds and the conflicting move returns 409. Manual customer posting and Billing use the same customer check. |
| N01 · Claim reimbursement | After reversal and an on-account payment, selecting a claim paid AED 150 against AED 50 owed. | The shared posting check rejects AED 150, accepts AED 50 and leaves zero outstanding. |
| R13 · PDF publication | Two cold-cache reads returned 200 and 503 and removed the valid file. | Both readers return 200 with the same committed bytes. The renderer runs outside the read transaction. |
| R16 · Production preflight | The CLI failed to parse. Startup admitted an unready four-founder roster. | Startup and CLI check the same prerequisites. Restricted onboarding permits activation, MFA and opening reconciliation. Normal startup requires clearance. |

[Workflow regressions](../tests/test_release_corrections.py) · [Financial boundary cases](../tests/test_rules.py) · [Dubai browser regression](../frontend/e2e/finance.spec.ts)

## Partial findings

| Finding | Local correction and evidence |
|---|---|
| R02 | The actual 0011 backfill on temporary tables exposed AED 45 funded late and attributed to a different actor. An additive audit records both and blocks production on exceptions. Both existing schemas had zero exceptions. |
| R05 | A missing event and closed claim returned 404 and 409 with zero scanner calls. The write transaction rechecks the parent. |
| R06 | MySQL checks document creation, issuer, snapshot and source journal or receipt payment. Wrong-journal and wrong-digest issues rolled back, leaving the draft available for valid issue. |
| R08 | A test-only archive excluded a development marker. The restore CLI imported the populated archive into a second local MySQL instance using a target profile. |
| R09 | An enrolled founder on a fresh browser can complete MFA when the account bucket is full. Address throttles remain active. |
| R17, R33 | Database checks lock and read the current seat and session, including initial-password status and recent verification for sensitive actions. An observer spanning succession rejected the outgoing actor and accepted the incoming actor. |
| R20 | The PDF process receives allowlisted environment variables. Six sample PDFs rendered locally. |
| R26 | Two unknown session cookies returned 401 and generated one bounded denial record. Known expired sessions are also covered. |
| R27 | The document index counts and pages authorized keys in SQL and loads only the requested records. Filtered, empty and second-page results passed regression. |

[Database controls](../migrations/versions/0012_release_corrections.py) · [Reporting and authorization tests](../tests/test_rules.py)

## Preservation and release checks

Before edits, the encrypted archive `masara-pre-release-corrections-20261204-055023.backup` passed digest verification and a development restore. Its SHA-256 is `a0054835437b84b7d982caa59219242b48d2262a07537b83366b1c1cd43f1c51`. Comparison with `masara-release-corrections-20261204-110700.backup` matched every pre-existing data row outside the Alembic revision (226 development, 25,960 test) and all four archived files byte for byte. Revisions 0001–0011 retain their committed contents.

Populated recovery restored 25,961 rows including the revision, verified both issued PDFs, and balanced nine journal lines at AED 5,700.00 per side. Corrupted ciphertext failed authentication. A missing original stopped backup publication. Both archives are in the ignored workspace backup directory.

A disposable production-profile rehearsal activated all four synthetic founders and enrolled MFA. Preflight exited 1 before setup and again after the AED 25 opening entry. It exited 0 after reconciliation approval. Normal startup then accepted an AED 10 posting. On the actual workspace, preflight correctly reports incomplete setup and a missing production profile. Founder verification also confirmed shared-password refusal. [Operational commands](../README.md#founder-accounts-backups-and-release-checks)

The full regression found one backend assertion about the dates displayed for a bank coverage gap. After correcting the message and adding two boundary cases, the final backend run passed all 170 tests. Vitest passed 23/23 and Playwright passed 15/15 across seven specs. TypeScript, ESLint and the Vite build passed. All 72 tracked Python files compiled. The backup, restore, preflight, founder onboarding and verification, recovery, readiness, HTTPS server and document-generation scripts ran. The packaged PowerShell launcher and shutdown succeeded under the disposable database directory owner.

## External requirements

| Owner | Evidence needed for production |
|---|---|
| Founders and accountant | Individual activation and MFA, finance-seat custody, applicable tax treatment, statutory details and signed-off opening balances. The implemented tax treatment requires confirmation that no VAT should be charged. |
| Hosting and website owner | R18 MySQL file ACLs still include broad Windows groups. R19 requires edge and service-worker inventory, route ownership and founder acceptance for `masaraai.com/admin/login`. Local route checks passed. |
| Operations | R08 separate off-host backup and key custody plus a recovery drill, R20 renderer isolation and limits, R26 off-host audit retention and alerts, R27 measured capacity, R30 a release-specific dependency attestation, and a supported host/database with a working scanner. |

Additional software cost was AED 0. No deployment or public-site change occurred.
