# Phase 2 completion report · CRM, sales and redesigned shell

**Review date · 3 December 2026.** Local development only. Nothing is deployed and the public Masara AI website is untouched. Sign in at [the local login](https://127.0.0.1:8443/admin/login) with an account from the private development credential file described in the [README](../../../README.md).

## What the reviewer can exercise

1. **Shell.** A dark, full-height sidebar lists the 11 approved modules in order. Procurement, Inventory, HR and Payroll are absent. You can collapse it to a 76 px icon rail; the choice persists across reloads. Below 1024 px it becomes a drawer with every module group expanded. The top bar has breadcrumbs, Ctrl/Cmd K search (modules, CRM views, leads and clients), notifications, a theme switch and a Create menu. Live create actions open the relevant CRM dialog. Inside CRM the dialog opens over the current record, so Cancel returns you to it. Planned actions are disabled and labelled with their phase.
2. **Business overview.** KPI cards, the sales pipeline, *My active leads*, *Leads by source*, *My follow-ups*, upcoming company follow-ups and recent activity come from MySQL and are badged **Live**. Financial performance and Active projects are badged **Demo data** and their notes say so. Pending approvals is badged **Planned**. The period selector (last 7, 30 or 90 days, or 12 months) applies to all period metrics.
3. **CRM workspace** (`/admin/crm`) has eight URL-addressable views: Overview, Pipeline, Leads, Clients, Enquiries, Meetings, Follow-ups and Activity.
   - Pipeline is a Kanban board. You can drag cards, or use the **Move** menu on each card from the keyboard.
   - Won opens conversion and Lost asks for a reason. A stale version is refused with a message and the board rolls back.
   - Lists have search, filters, pagination and CSV export.
   - Lead and client profiles show a stage stepper, record-linked actions and a filterable, append-only timeline.
4. **Duplicates.** Creating a lead or client with a matching name, email, phone or website shows possible duplicates before saving. Saving anyway requires an explicit, audited override.

## Verification evidence

| Check | Result | What was exercised |
|---|---:|---|
| Migration 0004 | **Applied to both schemas** | Pre-migration dumps were taken first (see Migration). No rows were lost. Backfilled columns have no nulls. |
| Pytest through FastAPI and MySQL/InnoDB | **49 passed, 0 failed** | All Phase 1 tests plus the CRM suites:<br>• Private routes, schema 0004 and metric accuracy against records<br>• Personal and company follow-ups, activity and client CSV exports with formula escaping<br>• Duplicate client hint and contact title<br>• Stale stage move (409) and Won-through-PATCH refusal (422); the returned version allows chained moves<br>• Conversion keeps post-sale follow-ups; timeline shows founder names<br>• No finance authority from CRM writes; file download needs a session; `.exe` rejected; non-founder denied |
| Vitest | **17 passed, 0 failed** | Navigation model, approved and excluded modules, search, AED formatting, role labels, CRM model helpers. A guard test rejects class names that collide with Tailwind utilities. |
| Playwright in installed Edge | **7 passed, 0 failed** | • Login and dashboard at 1440, 820 and 390 with an overflow check<br>• Sidebar collapse persistence, search, planned module, Create menu, notifications, theme and logout<br>• Mobile drawer to the pipeline<br>• Dashboard captures at five sizes, in both themes and both sidebar modes<br>• Full CRM lifecycle (below) |
| TypeScript, ESLint, Vite build | **Passed** | Charts are split into their own lazy bundle. |
| Persistence | **Passed** | See Persistence. |

Total automated cases: **73 passed, 0 failed.** Pytest reports an upstream httpx deprecation warning.

### CRM lifecycle test

The browser test creates a lead from the global Create menu and checks that this takes under 60 seconds with only essential fields. It then:

1. Assigns a founder, then reassigns the lead to another founder.
2. Checks that a second create shows the duplicate warning.
3. Adds an enquiry and updates its status.
4. Records a meeting with a decision and an action item; the action item becomes a follow-up.
5. Schedules a separate follow-up.
6. Drags the card to Contacted, then moves it to Qualified from the keyboard.
7. Converts the lead to a client.
8. Reloads the page and checks every record and timeline event.
9. Filters the timeline and checks the dashboard activity feed, the Won list view and the CSV export.

### Persistence

- **Development schema.** Record counts were identical before and after migration and across two full stop/start cycles of the API: 4 users, 6 leads, 6 follow-ups and 17 CRM events.
- **API reads.** An authenticated read through the API returned the same 6 leads and an open pipeline of AED 154,900 after each restart. Credentials were read in memory and never printed.
- **Test schema.** It holds the records from 8 separate browser runs, and each run started its own server.
- **Least privilege.** The runtime database user was refused `SELECT` on `alembic_version` during this check, which confirms least-privilege grants are still in force.

## Defects found and fixed during verification

| Defect | Fix |
|---|---|
| Horizontal overflow at 820 and 390 px. Tailwind 4 turned the semantic class `row-2` into `grid-row: 2`, so the dashboard rows sat side by side. `ring`, `overline` and `block` had the same problem. | Renamed the classes. Added a unit test that fails on utility-name collisions. |
| Pipeline overflowed the page on mobile. Visually-hidden card labels escaped the board's scroll container. | `.board` and `.table-scroll` are now containing blocks (`position: relative`). |
| A second quick board move was silently rejected as stale and rolled back. | `PATCH /crm/leads/{id}` returns the new version. The board uses it for the next move. |
| Every stage move also logged a redundant "Lead updated" event. | "Lead updated" now covers only fields without their own event (stage and owner have their own). |
| Conversion marked every open follow-up done, including post-sale work such as "Call Dana about pilot dates". | Winning closes only the automatic "Lead follow-up" chase. Losing still closes everything, as documented in [Business workflows](../../BUSINESS_WORKFLOWS.md). |
| Profile timelines showed "Founder" instead of the founder's name. | Profile detail now names actors and follow-up owners. |
| On a profile, the generic page-header **Record meeting** duplicated the record's own button. | Header actions are hidden on profiles. |
| The Create menu navigated away from the open record, so Cancel landed on the CRM overview. | Inside CRM the dialog opens over the current view. |
| "Planned" tags in the sidebar were clipped at the rail edge. | The nav column is constrained, and long labels wrap to two lines. |
| Mobile drawer showed no CRM sub-views. | Drawer groups start expanded. |

## Metric definitions {#metric-definitions}

All figures come from MySQL at request time. Periods are inclusive Dubai calendar dates, converted to half-open UTC instants. Archived leads are excluded everywhere.

| Metric | Definition |
|---|---|
| Open pipeline | Sum of opportunity estimates on leads in New, Contacted, Qualified, Discussion, Proposal or Negotiation. It is an estimate, never revenue. Leads without an estimate are counted separately as `missing_estimates`. |
| New leads | Leads created in the period. These form the cohort. |
| Conversion | Cohort leads now Won ÷ cohort leads. A conversion is timestamped when it happens, so the figure does not change later. |
| Won / Lost in period | Leads whose `won_at` / `lost_at` falls in the period, with the won estimate total. |
| Win rate | Won ÷ (Won + Lost) across all unarchived leads. |
| Active | Leads in any open stage. |
| My follow-ups | Your open follow-ups that are overdue or due within the next 7 days. Company figures cover every founder. |
| Leads by source | Count per recorded source. Each lead has exactly one source. |
| Lead ownership | Per founder: open count, open estimate and wins. |

## Migration

`0004_crm_completion` is additive:

- **New columns:** `leads.stage_changed_at`, `won_at`, `lost_at`; `parties.website`, `country`; `contacts.title`.
- **New indexes:** six, for owner/stage, creation date, follow-up agenda, activity time, and party email and phone.
- **Backfill:** `stage_changed_at` comes from the last stage or conversion event, or `created_at` when there is none, then becomes NOT NULL. `won_at` and `lost_at` come from conversion and loss events.

Downgrade is refused to protect data. Before applying, logical dumps of both schemas were written to `.local/backups/*-pre0004-20261203-014336.sql`. That folder is restricted to the workspace account and excluded from Git. No new tables were added, so runtime grants are unchanged.

## Screenshots

All are in [screenshots/phase2](../screenshots/phase2/). Mobile and profile captures are full-page. The sidebar is sticky, so in full-page captures it ends at viewport height. Dialogs are captured at viewport size.

| View | Captures |
|---|---|
| Dashboard | [1366](../screenshots/phase2/dashboard-1366.png), [1440](../screenshots/phase2/dashboard-1440.png), [1920](../screenshots/phase2/dashboard-1920.png), [tablet 820](../screenshots/phase2/dashboard-820.png), [mobile 390](../screenshots/phase2/dashboard-390.png), [dark 1440](../screenshots/phase2/dashboard-dark-1440.png), [dark 390](../screenshots/phase2/dashboard-dark-390.png) |
| Sidebar | [expanded](../screenshots/phase2/sidebar-expanded-1440.png), [collapsed](../screenshots/phase2/sidebar-collapsed-1440.png) |
| CRM | [overview 1440](../screenshots/phase2/crm-overview-1440.png), [overview 390](../screenshots/phase2/crm-overview-390.png), [pipeline 1440](../screenshots/phase2/pipeline-1440.png), [pipeline 390](../screenshots/phase2/pipeline-390.png), [lead form 1440](../screenshots/phase2/lead-form-1440.png), [lead form 390](../screenshots/phase2/lead-form-390.png) |
| Client profile | [1440](../screenshots/phase2/client-profile-1440.png), [390](../screenshots/phase2/client-profile-390.png), [timeline filtered](../screenshots/phase2/client-timeline-1440.png), [dark](../screenshots/phase2/client-profile-dark-1440.png) |
| Regression set | [login and dashboard per device](../screenshots/phase2/regression/) |
| Before redesign | [desktop](../screenshots/phase2/before-desktop.png), [mobile](../screenshots/phase2/before-mobile.png) |

## Limitations and open risks

- **Data on the dashboard.** Finance, the Active projects card and pending approvals are demonstration or planned content. Projects become live in Phase 3 (done; see the [Phase 3 report](PHASE_3_COMPLETION.md)). Finance becomes live only after the ledger phases.
- **Board interaction.** Pointer drag-and-drop uses native HTML drag events, which touch browsers do not fire. On touch screens and keyboards, use the per-card **Move** menu.
- **Search.** It matches module names, lead and client names, contacts, emails and phones. It does not search the text of notes or files.
- **Reminders.** Notifications appear in the app only. No email or WhatsApp is sent.
- **Testing scope.** Accessibility was checked with keyboard paths and accessible names in Edge only. A screen-reader audit and cross-browser testing remain open.
- **Local trust boundary (unchanged from Phase 1).** Anyone with the Windows account that owns `.local/private` can read the credentials, TLS key and database files. `scripts/start.ps1` and `scripts/local.py` reapply an ACL on that folder that grants only the account running setup. Run them from the same Windows account that should own the workspace.
- **Upload storage.** Uploaded files are limited to TXT, PDF, PNG and JPEG up to 1 MiB, checked by signature and stored in MySQL. Each upload is scanned with the local Microsoft Defender command-line scanner (`MpCmdRun.exe`, 30-second limit) before storage. A detection rejects the file with HTTP 422, and an unavailable scanner refuses the upload with HTTP 503. *Corrected 3 December 2026: an earlier version of this report said scanning was not implemented.* Scanning depends on Defender being present and current on this Windows machine.

## File inventory

| Location | Created or updated |
|---|---|
| Root | [CLAUDE.md](../../../CLAUDE.md) (new; points to AGENTS.md), [AGENTS.md](../../../AGENTS.md) (approved scope), [PROJECT_STATUS.md](../../../PROJECT_STATUS.md) (new), [README.md](../../../README.md). |
| [backend](../../../backend/) | `crm.py` (period metrics, structured stage history, overview/activity/CSV routes, enriched follow-ups, duplicate client hints, versioned edits), `crm_models.py`, `main.py` (period parameter, subscriptions route), `dashboard.py` (demo project list). |
| [migrations](../../../migrations/) | `crm_v4.py` snapshot and `versions/0004_crm_completion.py`. |
| [frontend/src](../../../frontend/src/) | New shell (`shell/`), dashboard (`dashboard/`), shared states (`components/ui/states.tsx`), module pages (`pages/Modules.tsx`), rewritten CRM workspace, editor, board and styles (`crm/`), `app.css`, `style.css`, `data.ts`, tests. |
| [frontend/public/brand](../../../frontend/public/brand/) | Compact ivory and forest logos (byte copies from the brand kit). |
| [frontend/e2e](../../../frontend/e2e/) | Rewritten workspace and CRM specs. |
| [scripts](../../../scripts/) | `browser_tests.py` forwards Playwright arguments (for example a spec filter). |
| [tests](../../../tests/) | `test_crm_phase2.py`; migration head assertion updated in `test_foundation.py`. |
| [docs](../../) | This report, product requirements, UI/UX, API, database and business-workflow updates, Phase 2 screenshots. |
