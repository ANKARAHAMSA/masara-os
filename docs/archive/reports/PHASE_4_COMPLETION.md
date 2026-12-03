# Phase 4 completion report · Accounting, expenses, subscriptions and renewals

**Review date · 3 December 2026.** Local development only. Nothing is deployed, and the public Masara AI website has not been changed. Additional software cost: **AED 0** (no new dependencies or services). Sign in at [the local login](https://127.0.0.1:8443/admin/login) with an account from the private development credential file described in the [README](../../../README.md). The finance seat holder is the account marked "Founder with the single finance seat".

The development database contains **no financial transactions**. The chart of accounts and expense categories are seeded as configuration. Every figure on the dashboard and on the Finance pages comes from posted journals, so everything reads AED 0.00 until the finance founder posts opening balances. The worked examples below ran only in the isolated test schema.

## What the reviewer can exercise

### 1. Finance (`/admin/accounts`)

Finance has seven views, plus *Expense request* and (for the seat) *Record* actions.

- **Overview.** This view shows:
  - Cash and bank balances.
  - Month-to-date revenue, expenses and net profit.
  - Receivables and payables, each with its overdue amount.
  - A six-month revenue and expense chart, with a data-table toggle.
  - A "Not profit, but on the books" panel. It lists operating cash in, customer advances (a liability), prepaid expenses (an asset), unapplied customer credits and estimated recurring subscription costs, which are not transactions.
  - Pending requests, renewals due, the period status, recent transactions and expenses by category.
- **Transactions.** Search and filter by type and date, then export to CSV. Each transaction opens to show:
  - Its balanced journal.
  - Allocations and the prepaid schedule.
  - Evidence files (Defender-scanned).
  - Reverse-and-reversed-by links.
  - *Reverse*, for the seat only.
- **Expense requests.** Any founder can draft, attach a receipt, submit or withdraw a request, and edit it while it is a draft or returned. The seat can approve, return or reject a request (return and reject need a note), then record it. Approval alone posts nothing. A request the founder paid personally becomes a payable to that founder, and can be reimbursed in the same step.
- **Receivables & payables.** Aging buckets (not yet due, 1–30, 31–60, 61–90 and 91+ days) with open and unapplied items. Also customer advances, with *Recognize*, and prepaid schedules, with *Recognize due months*.
- **Cash & bank.**
  - Account tiles link to each account's general ledger.
  - The seat can make transfers and add bank accounts (only the last four characters of the account number are stored).
  - Statement import: paste CSV lines, and the statement must add up to its closing balance.
  - Reconciliation: tick statement and ledger lines with equal totals, *Match*, *Unmatch*, then *Finalize* once every statement line is matched and the difference is AED 0.
- **Reports.** Profit and loss, balance sheet, cash flow (direct method), trial balance, general ledger, receivables and payables aging, expense breakdown and project profitability. Each report has its date range or as-of date and a CSV export. Reports covering an open period are marked *Provisional*.
- **Chart & periods.** Monthly periods are listed with their status and entry counts. The seat closes the earliest open month after it ends, and a closed month cannot be reopened. The page also shows the chart of accounts grouped by type, with balances and activate or deactivate controls (the seat cannot deactivate system accounts), and expense categories, including the miscellaneous ones that require evidence.

### 2. Recording transactions (seat only)

The *Record* menu offers eight types. Every one posts through the database gateway, which checks the journal and stores the balanced entry.

| Type | Posting |
|---|---|
| **Income** | *Received now:* Dr cash/bank, Cr income.<br>*Receivable:* Dr 1100, Cr income, with a due date.<br>*Advance received:* Dr bank, Cr 2200 (a liability, not revenue). |
| **Expense** | *Paid now:* Dr category account, Cr cash/bank.<br>*Payable:* Cr 2000 (supplier bill).<br>*Prepaid:* Dr 1200, then recognized monthly. |
| **Customer receipt / supplier payment** | Allocated to open items, oldest first. Any excess stays as an unapplied credit or advance. |
| **Transfer** | Between cash and bank accounts. Internal: excluded from cash-flow activities. |
| **Recognize advance** | Dr 2200, Cr 4000, capped at the customer's unearned balance. |
| **Manual journal and opening balances** | Multi-line entries that must balance. Manual journals cannot touch receivable, payable, advance, tax or prepaid control accounts. |

### 3. Subscriptions & Renewals (`/admin/subscriptions`)

- **Estimates.** Monthly and annual estimates, and the number of renewals due within 30 days.
- **Reminders.** Each reminder is raised once per 30-, 15-, 7- and 1-day window and appears in the notification bell and on the dashboard.
- **Subscription list.** Shows the stage, owner, project, payments recorded to date and a CSV export.
- **Who can do what.** The seat adds and edits subscriptions and marks them *Renewed*, which only moves the date and never posts. Any founder can *Request payment*. That creates a submitted expense request linked to the subscription.

### 4. Dashboard, shell and other pages

- **Dashboard.**
  - *Financial performance* is now **Live**: month-to-date revenue, expenses, profit and receivables, with the six-month chart. The demo badge and the synthetic figures are gone.
  - *Pending approvals* and a new *Renewals due* card are live.
  - Quick actions include *Submit expense*, and *Record transaction* for the seat.
- **Shell.**
  - The bell adds renewal notices, requests awaiting the seat, and the founder's own returned requests.
  - Ctrl/Cmd K finds transactions, expense requests and subscriptions.
  - The Create menu adds *Submit expense*, and *Record transaction* for the seat only.
- **Projects.** The project profile shows *Profitability*: posted revenue, costs and margin tagged to that project. The planned budget is still shown separately and is never revenue or expense.
- **Reports & Analytics.** Adds ten financial CSV exports.

## Accounting rules as implemented

- **Currency and numbers.**
  - All amounts are AED.
  - The API accepts amounts only as decimal strings with up to two places. Floats and integers are refused.
  - The database stores `DECIMAL(15,2)` values.
  - Prepaid schedules round each month to the fil and put the remainder in the last month.
- **Kinds of money stay separate.**
  - Cash movements (operating cash in and out) are separate from recognized revenue and expense (the P&L).
  - Liabilities are separate from income: customer advances (2200), supplier and founder payables (2000) and output VAT, which stays inactive.
  - Subscription costs are estimates in the subscription register and are never posted automatically.
- **Who can post.**
  - Only the designated finance founder can post, approve, record, reverse, reconcile, close periods, or edit the chart, categories and subscriptions. The server enforces this.
  - The other founders have read-only financial access. They can submit, edit and withdraw their own expense requests and can request renewal payments.
  - Drafts are private to their author.
- **Engineering controls.**
  - **Atomic, ordered writes.** Each write runs as one transaction at READ COMMITTED. The sequence is: identity, then a `finance_lock` row lock, then a re-check of the finance seat, then idempotency (UUID `Idempotency-Key`; a replay returns the first result), then the posting.
  - **Retries.** Deadlocks and lock-wait timeouts are retried up to three times.
  - **Versions.** Request, account, category and subscription edits carry a `version`, and a stale edit is refused with HTTP 409.
  - **Unique business keys.** Bank references and supplier bill references are unique per account or counterparty. A reversal frees its reference.
- **Immutability.**
  - The runtime database user can only read `journal_entries` and `journal_lines`.
  - Entries are written only by the `post_entry` SQL SECURITY DEFINER procedure. It refuses unbalanced, empty, inactive-account, closed-period and missing-counterparty journals.
  - Triggers block UPDATE and DELETE on events, journals, settlements and bank lines.
  - Triggers also block reopening or deleting a closed period and changing a finalized bank statement.
- **Corrections are reversals.**
  - A reversal mirrors the original lines on a date in an open period, at or after the original.
  - An invoice or bill with active allocations cannot be reversed until those allocations are reversed.
  - Reversing a receipt or payment releases its allocations.
  - A reversed request returns to *approved*.
- **Periods.**
  - Months are created contiguously as postings arrive.
  - Future dates are refused, and so are dates in or before the last closed month.
  - Close checks run before a month is closed: the trial balance must balance and receivables and payables must tie out to their open items. Unreconciled-statement and prepaid warnings are recorded with the close.
- **Reporting conventions.**
  - The fiscal year is January to December, pending finance sign-off.
  - Prior-year and current-year earnings are computed rather than journaled.
  - Cash flow uses the direct method. Each line's class comes from its counterpart account. Transfers are internal. Opening-balance lines are included in opening cash.

## Worked AED examples (independent reconciliation)

### A. Golden ledger (Pytest `test_golden_ledger_reconciles`)

Fourteen business events from 1 September to 30 November 2026 are posted through the API. Balances are then recomputed with raw SQL over `journal_lines`, without using any application code, and every report must agree with that arithmetic.

| # | Date | Event | Debit | Credit | AED |
|---|---|---|---|---|---:|
| 1 | 1 Sep | Opening balances | 1010 bank / 1000 cash | 3000 capital | 50,000 / 1,000 |
| 2 | 5 Sep | Milestone invoiced, project-tagged | 1100 | 4000 | 10,000 |
| 3 | 10 Sep | Hosting paid in cash | 6100 | 1000 | 200 |
| 4 | 15 Sep | Subcontract bill, project-tagged | 5000 | 2000 | 1,000 |
| 5 | 20 Sep | Customer receipt allocated to #2 | 1010 | 1100 | 4,000 |
| 6 | 5 Oct | Partial supplier payment of #4 | 2000 | 1010 | 600 |
| 7 | 6 Oct | Bank → cash transfer | 1000 | 1010 | 500 |
| 8 | 10 Oct | Customer advance received | 1010 | 2200 | 3,000 |
| 9 | 1 Oct | Annual licence, prepaid over 12 months | 1200 | 1010 | 1,200 |
| 10 | 12 Oct | Laptop (investing) | 1500 | 1010 | 2,500 |
| 11 | 15 Oct | Additional capital (financing) | 1010 | 3000 | 5,000 |
| 12 | 21 Oct | Founder's taxi request: recorded and reimbursed | 6500 / 2000 | 2000 / 1010 | 150 |
| 13 | 5 Nov | Advance recognized | 2200 | 4000 | 2,000 |
| 14 | Oct–Nov | Prepaid recognized for two months | 6100 | 1200 | 100 + 100 |
| 15 | 10–11 Nov | Ad spend posted twice, then reversed | 6300 ↔ 1010 | | 300 − 300 |

**Ledger arithmetic.** Bank 1010 = 50,000 + 4,000 − 600 − 500 + 3,000 − 1,200 − 2,500 + 5,000 − 150 − 300 + 300 = **57,050**. Cash 1000 = 1,000 − 200 + 500 = **1,300**.

| Statement | Result, equal to the raw SQL |
|---|---|
| **Trial balance** | Balanced. Closing debits = closing credits = **69,400.00**. Every row equals its raw balance. |
| **Profit and loss** | Income 12,000 − direct costs 1,000 = gross profit **11,000**. Operating expenses: hosting 200, licence 200 and taxi 150 = **550**. Ad spend nets to 0. **Net profit 10,450.** |
| **Balance sheet** | Assets 57,050 + 1,300 + 6,000 + 1,000 + 2,500 = **67,850**. Liabilities: payables 400 and advances 1,000 = **1,400**. Equity: capital 56,000 + current-year earnings 10,450 = **66,450**. 67,850 = 1,400 + 66,450. |
| **Cash flow** | Opening **51,000** (the opening balances). Operating **+4,850**, investing **−2,500**, financing **+5,000**, so closing is **58,350**, which equals bank plus cash. The transfer of 500 is reported as internal. |
| **Other reports** | General ledger 1100 runs 10,000 → 6,000. Aging shows receivables 6,000 in the 31–60 day bucket and payables 400. Harbour project profitability is 12,000 − 1,000 = 11,000, and total project margin equals net profit. Expense breakdown 1,550. Unearned advance 1,000. |

### B. Browser walkthrough (Playwright `finance.spec.ts`, December 2026)

The walkthrough runs on empty test books through the real UI:

- Income **5,000** received into the bank.
- Hosting **250** paid from the bank.
- A transfer of **1,000** from bank to cash.
- A cash expense of **40**, then reversed.
- The read-only founder's request for **120**, paid personally, which the seat approves and records as a payable.

| Statement | Result |
|---|---|
| **Profit and loss** | Income 5,000 − expenses (250 + 40 − 40 + 120) = net profit **4,630** |
| **Balance sheet** | Bank 3,750 + cash 1,000 = **4,750** = liabilities **120** (owed to the founder) + earnings **4,630** |
| **Cash flow** | Closing cash **4,750**, which reconciles to the ledger. The transfer of 1,000 is excluded. |
| **Bank reconciliation** | The statement shows opening 0, then +5,000, −250 and −1,000, closing **3,750**. All three lines are matched, the difference is 0 and the statement is finalized. |

A renewal-payment request from the read-only founder then leaves total assets unchanged at **4,750**, which shows that requests post nothing.

## Verification evidence

| Check | Result | What was exercised |
|---|---:|---|
| Backups before migration | **Taken** | `.local/backups/*-pre0006-20261203-063228.sql` for both schemas. These are local only and excluded from Git. |
| Migration 0006 | **Applied to both schemas** | 21 accounts, 12 categories, 13 triggers, the `post_entry` and `close_period` procedures. Downgrade to 0005 and re-upgrade on the test schema kept Phase 3 data (14 projects, 19 leads). Downgrade refuses to run if any finance event or request exists. |
| Pytest through FastAPI and MySQL/InnoDB | **84 passed, 0 failed** | All 67 Phase 1–3 tests (with the finance-authority probe moved to the real journal route) plus 17 accounting tests. See the list after this table. |
| Vitest | **22 passed, 0 failed** | Navigation (Finance and Subscriptions live, Invoices planned), AED formatting and amount validation, CSV statement parsing with quoted amounts, the renewal windows, finance links and the Tailwind class-name guard. |
| Playwright in installed Edge | **11 passed, 0 failed** (full suite, run sequentially after Pytest) | The Phase 2 and 3 specs, updated so the dashboard now expects live finance. The two finance specs above. Every capture asserts no horizontal page overflow at 1440 and 390 px, plus a dark-mode capture. |
| TypeScript, ESLint, Vite build | **Passed** | Finance (57 kB) and Subscriptions (13 kB) load as lazy bundles. |
| Persistence | **Passed** | See Persistence. |

The 17 accounting tests cover:

- The golden-ledger reconciliation.
- Period close order, the lock and forward-dated reversals.
- Reversal rules and reopened items.
- Rejected postings: unbalanced journals, control accounts, inactive accounts, future dates and float amounts.
- The database gateway: no runtime DML on journals, triggers that block UPDATE and DELETE, and refusal of direct procedure misuse.
- Founder permissions, including a seat transfer.
- Idempotency and uniqueness of business references.
- Concurrent posting (contiguous FN numbers) and a close race.
- Bank reconciliation.
- Subscription reminders: once per window, at 30, 15, 7 and 1 day.
- The dashboard reading the live ledger.
- Session-required routes.

Total automated cases: **117 passed, 0 failed.** Pytest reports an upstream httpx deprecation warning.

## Migration

Revision `0006_finance` is additive. It adds 21 tables:

- Configuration: `accounts`, `periods`, `counterparties`, `expense_categories`, `number_series`, `finance_lock`.
- Posting: `finance_events`, `posting_lines`, `journal_entries`, `journal_lines`, `settlements`, `prepaid_schedules`.
- Banking: `bank_statements`, `bank_lines`, `recon_matches`, `recon_members`.
- Requests and subscriptions: `expense_requests`, `request_events`, `subscriptions`, `renewal_reminders`, `finance_files`.

It also seeds the chart and categories, and creates the posting and close procedures and the immutability triggers. No existing table or row is altered. `demo_metrics` is kept for reference but no longer read.

`scripts/local.py migrate` sets `log_bin_trust_function_creators=1` on the dedicated local MySQL instance (binary logging is on), so the migration account can create the triggers. It also re-applies grants. The runtime user gets SELECT only on the journal tables and EXECUTE on the two procedures.

## Persistence

After the final build, the development API was restarted. The development schema reports:

- Revision **0006**.
- 4 users, 6 leads and 17 CRM events, unchanged.
- 21 accounts and 12 categories (configuration).
- **0** finance events, journal entries, requests, subscriptions and statements. No fictional transactions were seeded.

The browser suite resets only the finance tables of the **test** schema before it runs. `tests/ledger_reset.py` refuses to touch any other schema.

## Visual review

Captures are in [docs/screenshots/phase4](../screenshots/phase4/) at 1440 and 390 px, with a dark-mode overview:

- Finance overview, before and after posting.
- Income form.
- Transactions and transaction detail with its reversal.
- Expense request form and approval.
- Receivables and payables.
- Cash & bank, and the reconciliation workspace.
- Each financial statement.
- Chart and periods.
- Subscriptions.
- The live dashboard.

The Phase 2 and 3 screenshots were restored to their reviewed versions after the regression run.

## Phase 5 integration interfaces (prepared, not built)

- **Event source keys.** `finance_events.source_type` / `source_id` is unique, with `SOURCE_KINDS` reserved for quotations, invoices, credit notes and customer payments. A Phase 5 document posts once, through the same `post()` gateway, with idempotency.
- **Customers.** `counterparties.client_id` links one customer to one CRM client, so invoices settle against the receivables open-item and allocation engine (`/open-items`, `settlements`, `/settlements/{id}/reverse`).
- **Advances.** Customer advances (2200) and recognition already exist for advance and milestone invoicing.
- **VAT.** Accounts 1150 and 2100 are seeded but inactive. VAT needs an approved policy before Phase 5 activates them.

## Limitations and open risks

- **VAT.** No VAT is calculated. The VAT accounts are inactive until the founders approve a VAT policy.
- **Fiscal year.** The fiscal year is assumed to be the calendar year, pending finance sign-off. Year-end closing entries are not journaled: earnings are computed in reports.
- **Reconciliation is simplified.**
  - Statements are entered by pasting CSV; there is no bank feed or file upload.
  - Matches must have exact equal totals.
  - Bank charges found during reconciliation must be posted as normal transactions before matching.
  - Opening-balance entries are excluded from uncleared items.
- **Reminders are in-app only.** They are raised whenever the subscriptions list, overview or bell is loaded. There is no email or background scheduler.
- **Aging.** Aging uses current open balances as of the chosen date. It does not rebuild historical allocation states.
- **Cash flow.** Cash flow is gross. A reversed cash payment shows as both an outflow and an inflow within operating activities. The overview labels this figure "operating cash in", gross of reversals.
- **Out of scope.** Founder investment management, payroll and a service catalogue. Quotations, invoices and payments wait for Phase 5.
- **Development data.** The development books are empty. The finance founder should post opening balances at the chosen cutover date before the figures mean anything.

## File inventory

- **Database:** `migrations/finance_v6.py`, `migrations/versions/0006_finance.py`, `migrations/runtime_v6.py`, `scripts/local.py` (grants and the trigger flag).
- **Backend:** `backend/ledger.py` (posting gateway, settlements, reports), `backend/finance.py` (API), `backend/finance_models.py` (strict decimal models). Changes to `backend/main.py` (live dashboard; demo snapshot retired) and `backend/projects.py` (project profitability). `backend/dashboard.py` removed.
- **Frontend:** `src/finance/` (api, Forms, FinanceWorkspace, finance.css, tests) and `src/subscriptions/Subscriptions.tsx`. Updates to the shell, dashboard, navigation, reports, project profile and charts.
- **Tests:** `tests/test_finance.py`, `tests/ledger_reset.py`, `frontend/e2e/finance.spec.ts`. Updated Phase 1–3 tests and specs. `scripts/browser_tests.py` resets the test books.
