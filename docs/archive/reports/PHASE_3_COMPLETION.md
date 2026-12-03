# Phase 3 completion report · Projects and team management

**Review date · 3 December 2026.** Local development only. Nothing is deployed and the public Masara AI website is untouched. Additional software cost: **AED 0** (no new dependencies or services). Sign in at [the local login](https://127.0.0.1:8443/admin/login) with an account from the private development credential file described in the [README](../../../README.md).

## What the reviewer can exercise

1. **Projects** (`/admin/projects`). Four views: *Projects* (metric cards, search, status and lead filters, CSV), *All tasks* (mine or team; open, overdue, today, next 7 days, done or all; CSV), *Team activity* and *Weekly report*.
   - **Create** a project from the global Create menu or the page. Only name and CRM client are required. Optionally link one of that client's CRM opportunities, a project lead, team, start date, deadline, planned budget (AED), estimated hours, priority and scope.
   - **Project profile** (`?project=ID`) has four tabs: *Overview* (milestones, scope, team, profitability preparation, recent activity), *Tasks*, *Timeline* and *Files & meetings*. Header actions: edit, new task, record an internal meeting, attach a file and mark the project completed.
2. **Tasks.** Assignee (must be on the project team), priority, deadline, milestone, estimate and details. The task dialog edits fields, adds one level of subtasks as a checklist, takes comments and attachments, and archives.
   - **Board.** Five columns: To do, In progress, Blocked, Review, Done. Drag a card, or use its **Move** menu from the keyboard or a touch screen. A *List* layout gives a plain status select per task. Stale moves are refused and the board refreshes.
3. **My Workspace** (`/admin/workspace`). KPIs, *My tasks* (tick to complete), the daily update, optional time logging, today's team updates, your recent updates and CRM follow-ups.
   - **Daily update.** Three fields (completed, plan for tomorrow, blockers) and one button. Today or yesterday can be sent or revised. Tasks you completed that day are offered as one-tap chips. The browser test sends one in well under 30 seconds.
   - **Time.** Hours and minutes against a project and optional task, for today or the last 30 days. You can remove only your own entries.
4. **Internal meetings** reuse CRM meeting records with a new `project_id` link. They appear on the project and in its timeline.
5. **Reminders.** The bell adds your open tasks due within two days and milestones of projects you lead due within seven days to the CRM follow-ups. Reminders stay inside MASARA OS.
6. **Search.** Ctrl/Cmd K now also finds projects (name, client, PR reference) and tasks (title, TK reference). A task result opens the task dialog.
7. **Dashboard.** *Active projects* is now **Live**, from MySQL. It shows active, open and overdue task counts and per-project progress and health. Finance stays labelled demo data.
8. **Reports & Analytics.** Adds *Delivery exports*: projects, tasks and the weekly work report as formula-protected CSV, plus a link to the weekly report.

## Metric definitions

| Figure | Definition |
|---|---|
| Progress | Done ÷ live (unarchived) tasks, subtasks included, rounded to a whole percent. With no tasks, completed ÷ total milestones. A *Completed* project is 100 %. |
| Health | *Completed*, *Cancelled* or *On hold* when the status says so. Otherwise *Overdue* when the deadline has passed, *At risk* when any task is overdue or the deadline is within seven days and progress is below 75 %, else *On track*. |
| Active projects | Unarchived projects with status Planning, Active or On hold. |
| Open / overdue tasks | Live tasks not Done; overdue means a deadline before today (Asia/Dubai). |
| Completed this week | Tasks whose completion time falls Monday 00:00 to Sunday 24:00, Dubai time. |
| Hours | Sum of logged minutes ÷ 60. *Effort used* is logged ÷ estimated hours. |
| Daily updates expected | One per founder for each weekday (Monday to Friday) of the week up to today. |
| Planned budget | A planning figure only. It is never counted as revenue, cost or profit. Project profitability shows *Revenue later* until invoices and expenses are posted in the finance phases. |

## Verification evidence

| Check | Result | What was exercised |
|---|---:|---|
| Migration 0005 | **Applied to both schemas** | Pre-migration dumps first (see Migration). Development record counts unchanged afterwards. |
| Pytest through FastAPI and MySQL/InnoDB | **67 passed, 0 failed** | All 49 Phase 1–2 tests plus 18 Phase 3 cases:<br>• Project routes private; schema 0005 present<br>• Full workflow: CRM client → project → team → milestones → tasks → subtask → comment → daily update → complete → progress → weekly report<br>• Budget never appears as revenue or expense on the dashboard<br>• Internal meeting stored as a CRM meeting and linked to the project<br>• Team rules: assignee must be a member; the lead and members with open tasks cannot be removed<br>• Daily update only for today or yesterday; time only for members, within 30 days, never in the future, removable by its author<br>• CSV formula neutralisation; idempotent create; archived projects refuse writes<br>• File type and signature enforced, accepted files pass the Defender scan; downloads need a session<br>• Search and activity; a non-founder is denied |
| Vitest | **17 passed, 0 failed** | Navigation model now expects Projects and My Workspace live. Tailwind class-name guard covers the new styles. |
| Playwright in installed Edge | **9 passed, 0 failed** | Phase 2 specs unchanged and passing, plus the delivery workflow (below) and a teammate check on a 390 px phone. Every capture asserts no horizontal page overflow. |
| TypeScript, ESLint, Vite build | **Passed** | Projects and My Workspace load as their own lazy bundles. |
| Persistence | **Passed** | See Persistence. |

Total automated cases: **93 passed, 0 failed.** Pytest reports an upstream httpx deprecation warning.

### Delivery workflow test

The browser test signs in as a founder and:

1. Creates a CRM client from the Create menu.
2. Creates a project for that client with a teammate, deadline, planned budget and estimate.
3. Adds two milestones and three tasks (one assigned to the teammate).
4. On the first task, adds a subtask, a comment and ticks the subtask.
5. Drags a task to In progress, then uses the **Move** menu to mark another Done, and checks the list layout.
6. Records an internal meeting and attaches a text file (scanned by Defender).
7. Checks progress (2 of 4 items, 50 %).
8. In My Workspace, completes a task, sends the daily update in under 30 seconds and logs 2 h 30 min.
9. Reloads, checks 3 of 4 done and 2.5 h logged, and checks the timeline events.
10. Opens the weekly report and its CSV, which include the completed task and the blocker.
11. Finds a task through Ctrl K, and checks the overview, the team task list, the live dashboard card and dark mode.

## Migration

Revision `0005_projects` is additive. Before applying it, logical dumps of both schemas were written to `.local/backups/*-pre0005-20261203-021027.sql`.

- **New tables** (frozen snapshot `migrations/projects_v5.py`): `projects`, `project_members` (unique project and user), `milestones`, `tasks` (self-reference for subtasks), `task_comments`, `daily_updates` (unique user and day), `time_entries` (CHECK 1–1440 minutes), `project_events` and `project_files`.
- **Changed table:** `meetings.project_id` (nullable, indexed, foreign key to `projects`).
- Runtime code imports `migrations/runtime_v5.py`, which combines the CRM v4 and project v5 tables.
- Downgrade is refused until an archival migration exists.
- **Runtime grants** (`scripts/local.py`) are least privilege:
  - SELECT, INSERT and UPDATE on projects, milestones, tasks and daily updates.
  - Members also allow DELETE (team removal). Time entries allow SELECT, INSERT and DELETE.
  - Comments, events and files are append-only (SELECT, INSERT).
- **Applying without the ACL reset:** `scripts/local.py migrate` upgrades both schemas and reapplies grants without touching the `.local/private` ACL.

## Persistence

After the migration the development API was restarted on the Phase 3 build. The development schema still holds 4 users, 6 leads, 6 follow-ups and 17 CRM events, with the AED 154,900 pipeline unchanged. It has no projects yet: no sample delivery data was written to development. Every Phase 3 route and page answered HTTP 200 for a founder. The dashboard response carries live `delivery` figures and no longer contains the demo project list. Phase 3 records created by the tests in the isolated test schema survived repeated test-server restarts and the browser test's full reload.

## Visual review

Screenshots are in `docs/screenshots/phase3`. Review found and fixed:

- The task board stretched the whole page on phones, because `.page` grid children kept their content width. Fixed globally with `min-width: 0`.
- The "Project created" message was cleared by the navigation that followed it.
- The daily update remounted after saving, so its confirmation vanished and a half-typed update would have been lost when a task was completed.
- Form hints and required markers were part of controls' accessible names. Hints now sit outside the label and the marker is drawn in CSS.
- The fifth board column was clipped at 1440 px, and the board help text touched the toolbar.
- The completed-task chips could repeat and grow without limit. They are now de-duplicated and capped at six.

| View | Captures |
|---|---|
| Projects overview | [1440](../screenshots/phase3/projects-overview-1440.png), [390](../screenshots/phase3/projects-overview-390.png) |
| Project form | [1440](../screenshots/phase3/project-form-1440.png), [390](../screenshots/phase3/project-form-390.png) |
| Project profile | [1440](../screenshots/phase3/project-profile-1440.png), [390](../screenshots/phase3/project-profile-390.png), [timeline](../screenshots/phase3/project-timeline-1440.png) |
| Task board | [1440](../screenshots/phase3/task-board-1440.png), [390](../screenshots/phase3/task-board-390.png), [dark](../screenshots/phase3/task-board-dark-1440.png) |
| Task dialog | [1440](../screenshots/phase3/task-detail-1440.png), [390](../screenshots/phase3/task-detail-390.png) |
| All tasks | [1440](../screenshots/phase3/all-tasks-1440.png) |
| My Workspace | [1440](../screenshots/phase3/my-workspace-1440.png), [390](../screenshots/phase3/my-workspace-390.png), [dark](../screenshots/phase3/my-workspace-dark-1440.png) |
| Weekly report | [1440](../screenshots/phase3/weekly-report-1440.png), [390](../screenshots/phase3/weekly-report-390.png) |
| Team activity | [390](../screenshots/phase3/team-activity-390.png) |
| Dashboard with live projects | [1440](../screenshots/phase3/dashboard-live-projects-1440.png) |

The captures come from the test schema, which accumulates sample projects across test runs; repeated names such as "Cedar website rebuild …" are test data.

## Limitations and open risks

- **Profitability is preparation only.** Planned budget, estimated and logged hours are shown. Revenue, cost and margin need posted invoices and expenses from the finance phases. Hours carry no cost rate.
- **Task structure.** Subtasks are one level deep. There are no task dependencies, recurring tasks or a Gantt chart; the timeline is an event history, not a schedule view.
- **Progress counts subtasks** as items equal to tasks. A project with many small subtasks moves faster than its board's card count suggests.
- **Board on touch screens.** Native drag events do not fire on touch browsers. Use the **Move** menu or the list layout.
- **Daily updates** can be sent or revised only for today and yesterday. There is no approval or reminder push.
- **Reminders** appear in the app only. No email, WhatsApp or push notification is sent.
- **Search** covers project names, client names, references and task titles. It does not search comments, updates or file contents.
- **Access model.** All four founders see and edit every project, as for CRM. Per-project visibility and non-founder roles are not implemented.
- **Uploads** keep the Phase 2 limits: TXT, PDF, PNG and JPEG up to 1 MiB, signature-checked and Defender-scanned, stored in MySQL.
- **Testing scope.** Keyboard paths and accessible names were checked in Edge only. A screen-reader audit and cross-browser testing remain open.
- **Local trust boundary** is unchanged from Phases 1–2: anyone with the Windows account that owns `.local/private` can read its credentials and keys.

## File inventory

| Location | Created or updated |
|---|---|
| Root | [AGENTS.md](../../../AGENTS.md), [PROJECT_STATUS.md](../../../PROJECT_STATUS.md), [README.md](../../../README.md). |
| [backend](../../../backend/) | `projects.py` (new router: projects, members, milestones, tasks, comments, files, daily updates, time, activity, overview, search, weekly report, CSV), `projects_models.py` (new), `crm.py` (meetings link to projects), `crm_models.py`, `main.py` (router and live dashboard `delivery`), `dashboard.py` (demo projects removed). |
| [migrations](../../../migrations/) | `projects_v5.py`, `runtime_v5.py`, `versions/0005_projects.py`. |
| [scripts](../../../scripts/) | `local.py`: runtime grants for the new tables and the `migrate` mode. |
| [frontend/src](../../../frontend/src/) | New `projects/` (API client, workspace, forms, task board, styles) and `workspace/MyWorkspace.tsx`. Updated `main.tsx`, `data.ts`, `shell/Shell.tsx` (Create, search, reminders), `dashboard/Dashboard.tsx`, `pages/Modules.tsx` (Reports), `app.css`, `data.test.ts`. |
| [frontend/e2e](../../../frontend/e2e/) | `projects.spec.ts` (new). |
| [tests](../../../tests/) | `test_projects.py` (new); migration head assertion in `test_foundation.py`. |
| [docs](../../) | This report, the Phase 2 report correction, API and database design updates, Phase 3 screenshots. |
