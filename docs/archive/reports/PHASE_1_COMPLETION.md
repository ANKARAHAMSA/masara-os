# Phase 1 local implementation review

**Review date · 3 December 2026.** The local application runs at [the founder login](https://127.0.0.1:8443/admin/login). Four individual synthetic accounts, backend authorization, session management, a branded dashboard and the planned module routes are available. Only the private local foundation is approved. Phase 2 awaits founder review.

## What the reviewer can exercise

1. Open the [private development credential file](../../../.local/private/development-founders.json) and sign in as Amir. The account menu shows his administrator designation. He can read the demo overview. A valid authenticated POST to the journal posting route returns 403 for him and the two ordinary founders. Nora holds the unique finance seat and receives 501 on that route because posting is unimplemented.
2. Review June's labeled demo figures. Synthetic revenue of AED 48,600 less expenses of AED 21,400 produces net profit of AED 27,200. Outstanding invoices are AED 18,400. Six monthly observations feed the chart. Four sales stages total 28 potential leads. Counts and amounts come through the backend. The tasks, team events and reminder texts are illustrative backend fixtures.
3. Switch the chart to its accessible data table. Search workspace destinations with Ctrl/Cmd K, open a planned module, return to the dashboard, review reminders, change theme or inspect/revoke personal sessions. Global search searches destinations. Quick actions operate on existing interface features.
4. Sign out, revisit a protected URL, and verify redirection to login. For password recovery use the documented custodian-issued code and reset form. An administrator cannot mint a code, impersonate another user or grant a role from the browser. [Windows runbook](../../../README.md)

## Verification evidence

| Check | Result | What was exercised |
|---|---:|---|
| Pytest through FastAPI and MySQL/InnoDB | **22 passed, 0 failed** | Protected reads, four founder identities, independent admin/finance capabilities, direct posting denial and audit, cookie attributes, CSRF, wrong origin, expiry, throttling, session ownership/revocation, reset expiry/replay, immutable privilege grants, migration head and fixture reconciliation. |
| Vitest | **4 passed, 0 failed** | AED formatting, destination matching, empty results and navigation set. |
| Playwright in installed Edge | **4 passed, 0 failed** | Protected deep link, login and dashboard at three sizes, chart/data toggle, horizontal overflow check, keyboard search, planned page, reminders, dark theme and logout. |
| TypeScript, ESLint and Vite | **Passed** | Production build includes separate entry and chart bundles. Pinned dependency trees are available for npm and Python. |
| Local operations | **Passed** | Fresh private MySQL initialization, separate test/dev schemas and credentials, Alembic upgrades to 0002, repeatable bootstrap, Windows shutdown/restart and authenticated development smoke test over the pinned local certificate. The existing MySQL80 service remained stopped. |

Total automated cases: **30 passed, 0 failed**. The backend test client reports an upstream httpx deprecation warning. Vite reports a base-prefixed public artwork URL resolved at runtime. Browser captures verify that artwork loads. The Windows browser runner bounds TLS shutdown and closes its test server. Forced client disconnects during browser teardown may produce a connection-reset log entry.

| Browser size | Login | Dashboard |
|---|---|---|
| Desktop · 1440 × 960 | [Login](../screenshots/login-desktop.png) | [Dashboard](../screenshots/dashboard-desktop.png) |
| Tablet · 820 × 1100 | [Login](../screenshots/login-tablet.png) | [Dashboard](../screenshots/dashboard-tablet.png) |
| Mobile · 390 × 844 | [Login](../screenshots/login-mobile.png) | [Dashboard](../screenshots/dashboard-mobile.png) |
| Desktop dark theme | — | [Dashboard](../screenshots/dashboard-dark.png) |

Images are full-page browser captures at the listed viewport dimensions. Visual review led to a tablet login layout adjustment, removal of unintended overlines on card labels and a capture wait for rendered login content.

## Implementation decisions and limits

- Windows runs the installed MySQL 8.0.46 binary with a dedicated data directory and port. FastAPI serves the Vite build over local HTTPS. This phase did not exercise the proposed Compose/reverse-proxy deployment or the actual public site. Local routes outside the two ERP namespaces return 404.
- The source kit supplies PNG logos and original forest artwork. The temporary interface stack is Segoe UI, Arial and system sans-serif. Official Masara Sans binaries and embedding rights remain open. Visual checks covered Edge on Windows at representative viewports. Independent screen-reader, native mobile and cross-browser audits remain open.
- MySQL holds identity, the finance seat, session digests, authentication buckets, audit history, reset-token digests and an explicitly synthetic metric table. Financial writes, journal entries, official documents, CRM records, outbound notifications and report exports are future work. Placeholder routes say so in the UI.
- The runtime DB account has no direct user/finance-seat updates or audit edits. Password changes use a narrow definer routine that consumes a valid token. Local Windows account ownership remains a trust boundary. The setup operator can access generated credentials, backup-equivalent data files, migration secrets and recovery handoffs. Host-level compromise remains outside application RBAC.
- Recovery handoff is local and manual. Production mail, separate OS service identities, trusted TLS issuance, MFA, off-server audit protection, retention, restore drills and security review remain open. This four-founder fixture exposes no public registration, employee provisioning, impersonation or finance-seat reassignment. The administration flag confers no user-management endpoint in this release.
- The approved screenshot and demonstration-data exception apply to this phase. Replace sample figures with posted ledger and operational data only when those modules have passed their acceptance gates.

## File inventory

| Location | Created or updated |
|---|---|
| Root | [.gitignore](../../../.gitignore), [AGENTS.md](../../../AGENTS.md), [README.md](../../../README.md), [alembic.ini](../../../alembic.ini), [requirements.in](../../../requirements.in), [requirements.txt](../../../requirements.txt). |
| [backend](../../../backend/) | Package initializer, local configuration, MySQL metadata, security helpers, HTTP routes, dashboard projection, credential and demo seeding, recovery issuance. |
| [migrations](../../../migrations/) | Alembic environment and revision template, frozen initial schema, 0001 foundation and 0002 single-use password recovery. |
| [frontend](../../../frontend/) | Package manifest and lock, Vite/TypeScript/Tailwind/shadcn configuration, ESLint/Vitest/Playwright configuration and HTML entry. |
| [frontend/src](../../../frontend/src/) | Workspace shell, login, recovery, sessions, overview cards, shared button and class utility, typed fetch/data functions, unit tests and responsive stylesheet. |
| [frontend/public/brand](../../../frontend/public/brand/) | Six byte-for-byte copies of the official logo, mark, favicon and forest-sweep files. |
| [scripts](../../../scripts/) | Windows start/stop, private MySQL bootstrap, HTTPS service, readiness probe and isolated browser-test runner. |
| [tests](../../../tests/) and [frontend/e2e](../../../frontend/e2e/) | Backend fixtures, authorization/session/migration/recovery tests and Playwright viewport/workflow tests. |
| [docs](../../) | This review, updated phase status in the roadmap, and seven screenshots. |
| Ignored local state | Python runtime/environment, npm modules, caches, built SPA, dedicated database, synthetic credential files, TLS key/certificate and service logs. |

The next approval concerns CRM and quotation workflows. Production hosting and financial-policy decisions remain in the [product decision register](../../PRODUCT_REQUIREMENTS.md).
