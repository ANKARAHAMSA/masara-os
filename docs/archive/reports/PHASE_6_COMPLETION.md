# Phase 6 completion report · Reports and system integration

Delivered with [Phase 5](PHASE_5_COMPLETION.md). Every metric is computed from MySQL records through the existing ledger and CRM/project queries. Pipeline estimates, accepted quotations, project budgets, invoiced amounts, recognized revenue and cash receipts are shown separately and never summed together.

## What the reviewer can exercise

**Reports & Analytics** lists 17 reports in five groups, each with date or as-of filters, in-report search, summary cards, tables and CSV, Excel and PDF export of the same figures.

| Group | Reports |
|---|---|
| Financial | Financial overview, profit and loss, balance sheet, cash flow, trial balance, invoiced / recognized / cash, expenses by category, project profitability |
| Sales | Pipeline to cash, sales and lead conversion, quotation conversion |
| Receivables | Outstanding invoices and payment aging (reconciled to the receivables ledger), payments received, payables aging |
| Team | Founder activity, weekly productivity |
| Subscriptions | Subscriptions and renewals |

Also delivered: the company-wide dashboard billing card (invoiced and received this month, outstanding, overdue, open quotations, most overdue invoices, accepted-but-unbilled quotations, your drafts); a unified timeline per client, project or lead (CRM, meetings, project updates, documents and finance, filterable by source) under *Reports → Client & project timeline*; global search (Ctrl K) that now also finds quotations, invoices, receipts and credit notes; notification-bell items for overdue invoices, expiring or expired quotations, accepted-but-unbilled quotations and unapplied credit; quick actions *New quotation*, *New invoice* and *Record customer payment* in the Create menu.

Cleanup: the planned placeholders for Quotations, Invoices and Reports are gone and navigation shows them as live. The demonstration dashboard snapshot was already retired in Phase 4. *Documents* was completed in the final refinements.

## Rules

- Revenue recognized = Cr 4000 on issued invoices net of credit notes. Invoiced = issued invoice totals. Cash = posted receipts. Outstanding = ledger residual of receivable lines; the outstanding report shows a tie-out to the receivables account.
- Founders read every report. Non-founder teammates keep their delivery exports only; the backend refuses report endpoints for them.
- Exports are audited, CSV has a BOM, XLSX is written with numeric cells, and both neutralise spreadsheet formulas.

## Verification

Same run as Phase 5: pytest 101 (6 report tests: every report on empty and populated books, golden figures 2,499.60 invoiced / 2,083.00 recognized / 1,416.60 cash / 666.40 outstanding, aging and notifications, exports, sales/team/subscription reports, timeline, search and authorization), Vitest 22, Playwright 12, TypeScript, ESLint and build. Screenshots: [phase6](../screenshots/phase6/) (dashboard, revenue report, profit and loss, outstanding, timeline at 1440 and 390 px).

## Limitations

- Reports are on-demand queries; there is no scheduled report delivery.
- Charts remain on the dashboard; report screens are tables and cards.
- Timelines list the 60 most recent items per request.
- Weekly productivity depends on founders logging time and updates.
