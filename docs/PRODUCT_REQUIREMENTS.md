# MASARA OS · Product requirements

**Decision requested.** Approve a local-first design for one company, four named founders, one finance signatory and future employees. The first release connects a sale to delivery, collection and the ledger. A founder should be able to drill from a dashboard number to the records that explain it.

## Planning pack

| Review question | Specification |
|---|---|
| Where does each module run and which module can change a record? | [System architecture](SYSTEM_ARCHITECTURE.md) |
| Which records and constraints support those boundaries? | [Database design and ER diagram](DATABASE_DESIGN.md) |
| Who may act, including administrators? | [Permission matrix](RBAC_MATRIX.md) |
| What changes the books and how are corrections recorded? | [Accounting design](ACCOUNTING_DESIGN.md) |
| How does a record move from one person or module to the next? | [Business workflows](BUSINESS_WORKFLOWS.md) |
| What can a client request? | [API design](API_DESIGN.md) |
| How do the dashboard, working screens and documents look and behave? | [UI and UX design](UI_UX_DESIGN.md) |
| What protects identities, files, records and backups? | [Security design](SECURITY_DESIGN.md) |
| In what order is the system built, tested and released? | [Implementation roadmap](IMPLEMENTATION_ROADMAP.md), [testing strategy](TESTING_STRATEGY.md), [deployment plan](DEPLOYMENT_PLAN.md) |
| Which rules apply to future engineering sessions? | [Project instructions](../AGENTS.md) |

## Users and outcomes

| User | Outcome |
|---|---|
| Founder | See company finances and reports, own leads, prepare quotes, run projects and submit expenses using an individual account. |
| Designated finance founder | Control issuance, approvals, money movement records, journal posting, corrections, reconciliation and closing. Identify every posting's source and actor. |
| Employee | Work on assigned leads and projects, record time or progress and submit expenses. Access follows assignment and ownership. |
| Administrator | Provision employees, disable ordinary accounts, revoke sessions and inspect security events. Protected founder identity and finance succession have a separate recovery procedure. |

## Release requirements

| ID | Deliverable | Acceptance evidence |
|---|---|---|
| R1 · Private access | Four separately provisioned founders, invitation/activation, login, logout, reset, device sessions, user administration, auditable changes and a future MFA challenge step. | Anonymous deep links require login. Revocation takes effect on the next request. Each founder sees the same company finance totals. Only the designee can post. |
| R2 · Dashboard | Personalized home with financial, sales and work views. | Every figure has a period or as-of date, a source and a filtered drill-through. A fresh database shows empty states and real zero balances. |
| R3 · CRM | Record enquiries, deduplicate leads, assign ownership, move stages, schedule follow-ups, log notes/meetings, win/lose with reasons, convert into client/contact records. | One conversion survives retries. Timeline preserves ownership, stage and outcome history. Reusing an existing client preserves its history. |
| R4 · Quotations | Itemized, numbered, branded versions with prices, discounts, VAT policy, validity, scope, terms, acceptance/rejection evidence and PDF. | An issued revision reproduces its totals after prices or client addresses change. One accepted revision supplies project and billing data. |
| R5 · Delivery | Assign teams, manage Kanban tasks, milestones, deadlines, comments, documents, daily completed work, next-day plans and blockers. Enable time tracking by policy. | A team member can update assigned work by keyboard or touch. A weekly report reproduces the underlying daily entries. |
| R6 · Billing | Advance, milestone and final invoices, due dates, receipts, partial settlement, credits, refunds and overdue tracking. | Two submissions for the same installment or bank receipt create one transaction. An amount due reconciles to the receivables control account. |
| R7 · Accounting | AED double entry, chart, journals, GL, AR/AP, receipts, cash and bank, reconciliation, configurable and miscellaneous expenses, project costs, recurring requests and period locks. | A finance founder can trace an expense from receipt to project and trial balance. An open-period correction leaves the original and the closed period intact. |
| R8 · Reports | Daily/weekly work, monthly finance, sales conversion, lead performance, outstanding invoices, expense breakdown, project profitability, GL, trial balance, P&L, balance sheet and cash flow. | UI, PDF and Excel share filters, definitions, data scope and totals. Private exports carry the report date and data cutoff. |
| R9 · Documents and reminders | Client contracts, quote and invoice PDFs, receipts, project files and internal notifications for follow-ups, payments and deadlines. | Downloads recheck permission on the parent. A retry produces one reminder per recipient and occurrence. Closed tasks and settled invoices suppress stale reminders. |
| R10 · Operations and design | Isolated ERP routes, both themes, responsive layouts, accessible controls, local-first tests and recoverable backups. | Public route regression checks, accessibility review and an isolated restore drill pass before launch. |

V1 excludes payroll, inventory, founder investment and shareholder management. The chart retains equity and retained earnings. Single-entity AED books, accrual reporting and internal reminders are proposed boundaries. External client messaging, extra currencies and multiple legal entities need separate requirements.

## Dashboard and reporting contract

Use posted journal data for financial results. Scope operational data separately. Financial intervals use inclusive business dates, stored UTC instants use half-open boundaries converted from company time. Proposed business timezone is Asia/Dubai. Show monthly flows alongside explicitly dated stocks. Default current-month stocks to today, historical stocks to period end. Hide restricted cards before fetching their data.

| Measure | Definition and drill-through |
|---|---|
| Monthly revenue, expenses, net profit | Revenue is net service revenue after credits. Expenses include direct costs and operating expenses. Net profit adds other income to revenue and subtracts all expenses. Show other income separately on drill-through. Drill to P&L account lines. |
| Cash balance | Posted debits less credits through as-of date on cash/bank accounts, including opening balances. Drill to cash GL and separately show reconciliation status. |
| Outstanding / overdue | Remaining invoice debit items as of cutoff. Show open customer credits separately and reconcile net AR. Overdue requires positive remainder and due date before the as-of date. |
| Revenue vs expenses | Same reporting definitions and period as P&L, bucketed by month in chronological order. A zero bucket is valid only after a successful query. |
| Active projects | Count projects in active delivery status at the displayed snapshot (home defaults to current). Drill to that status. |
| Leads, conversion, performance | Count distinct leads created in selected cohort. Conversion = cohort leads first converted by cutoff / all cohort leads. Zero denominator displays “No leads”. Show counts by recorded acquisition owner/source. |
| Pipeline | Current open leads by stage. Show count and sum of estimated AED value, with count of missing estimates. Label snapshot as current even on historical cohort views. |
| Deadlines, follow-ups | Open tasks/milestones or follow-ups due within the next seven company dates including today, with overdue work in its own group. |
| Recent transactions | Latest authorized posted events ordered by posting timestamp and ID, with effective date visible. |
| Individual progress, team activity | Assigned tasks by current status, completed/total with denominator, daily entries by work date, recent scoped business activity. Display current workload separately from historical work reports. |
| Expense breakdown, project profitability | Group posted expense lines by frozen category/project. Profitability = posted project income minus attributable posted costs. Show unassigned costs separately. Logged hours are informational unless an approved costing policy exists. |
| Monthly pack | P&L for interval, balance sheet and aging at end, cash flow for interval and period status. Open periods carry “Provisional”. Work reports use project/member/date. Sales reports show cohort size, owner, source and lost reasons. |

## Decisions for approval

| Decision | Owner | Needed by | Proposed handling until resolved |
|---|---|---|---|
| D1 · Four identities, protected recovery contacts, finance designee and succession custodians | Founders | Local identity acceptance with test users, actual identities before launch | Exactly one active finance founder. Use synthetic accounts locally. |
| D2 · Legal entity details, VAT registration, effective dates, exemptions, tax points, input recovery, rounding, credit note fields, eInvoicing applicability and language | Finance founder + qualified adviser | Before enabling official issuance | Draft-only outside approved test policy. Review official UAE guidance for the company's situation. [FTA VAT](https://tax.gov.ae/en/taxes/Vat.aspx) · [MoF eInvoicing](https://mof.gov.ae/en/about-us/initiatives/einvoicing/) |
| D3 · Fiscal year, opening balances by party, recognition policy, cost attribution, number series and cutover date | Finance founder + accountant | Before production opening entry | Accrual AED, month locks, immutable source documents. Sign off the worked examples. |
| D4 · Hosting, existing route owners, proxy privileges, public scripts/service workers, available MySQL/PDF runtime and backup destination | Hosting owner | Before staging on target topology | Local Compose only. Choose the path-capable deployment in the deployment plan once verified. |
| D5 · Official font files and embedding rights, bilingual documents, template proof and accessibility | Brand owner | Before branding sign-off | Retain supplied logos. Use identified temporary type fallback in prototypes. |
| D6 · Employee visibility, commercial sign-off, time tracking, self-claim approval and reminder recipients/channels | Founders | Before corresponding workflow acceptance | Scoped employee access, finance-issued quotations, time tracking disabled by default, disclosed finance self-approval and in-app reminders. |
| D7 · Retention, restore targets, operator custody and recovery factors | Founders + operator | Before production | Exercise proposed recovery targets with synthetic data and record results. |

Approval authorizes a subsequent **local implementation phase only** when requested. Production adoption has its own evidence gates.

## Founder decisions for local Phase 2

AED is the base currency. Use existing infrastructure where capacity permits, targeting zero additional software and hosting cost. All four founders manage CRM. Each dashboard shows that founder’s leads and reminders alongside company pipeline totals. Detect duplicate opportunities, retain ownership and stage history, and allow audited overrides for separate work. Keep an exportable record of activity, including client enquiries, meetings, decisions, action items and follow-ups.

Future quotations use manually entered services, descriptions and prices. There is no service catalogue. Later phases cover expenses submitted for finance approval, subscriptions and renewals, internal meetings and personal reminders, project profitability and reporting. Dedicated founder investment management is excluded.

| Future production identity | Financial authority |
|---|---|
| shahin@masaraai.com | Designated finance founder |
| fahim@masaraai.com | Founder, financial read-only |
| abner@masaraai.com | Founder, financial read-only |
| hafiz@masaraai.com | Founder, financial read-only |

Technical administration confers no financial editing authority. Local work uses the four synthetic accounts. Production requires secure individual onboarding and unique credentials.

## Approved scope additions and exclusions (December 2026)

| Approved | Excluded |
|---|---|
| Personalized founder dashboards, lead ownership and duplicate lead detection | Service catalogue |
| Expense requests with finance-founder approval | Founder investment management |
| Subscriptions and renewals: trade licence, hosting, domains, software, AI API usage and budgets, monthly/annual cycles, actual payments, renewal dates, auto-renew status, receipts, internal reminders, finance approval and accounting integration | Payroll and HR |
| Internal meeting notes, decisions and action items, personal reminders | Inventory and procurement |
| Unified client activity timeline, complete activity and audit history, data exports | Native mobile applications |
| Project profitability | Paid AI integrations |
| Secure password management, two-factor readiness, encrypted backups and recovery testing | |

Scheduled renewals never create expenses or postings automatically. Estimated recurring costs stay separate from confirmed, finance-approved transactions. Estimated pipeline values are never revenue. The Phase 2 metric definitions are in the [Phase 2 report](PHASE_2_COMPLETION.md#metric-definitions).
