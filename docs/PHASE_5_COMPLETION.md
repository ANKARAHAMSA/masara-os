# Phase 5 completion report · Quotations, invoices and payments

Delivered together with [Phase 6](PHASE_6_COMPLETION.md) on 3 December 2026. Local development only; nothing is deployed. Phase 4's accounting engine is used unchanged: every posting goes through `ledger.post`, `ledger.settle` and `ledger.reverse`.

## What the reviewer can exercise

Sign in as the finance founder and open **Quotations**, **Invoices** (with *Payments & receipts* and *Credit notes*) and **Settings → Company and document settings**. Any founder can draft quotations; only the finance founder issues, accepts, invoices, takes payments and raises credit notes. Every rule is enforced by the backend, not only hidden in the UI.

- Quotations: manual services, quantities, rates and descriptions; percentage, fixed and complimentary discounts; numbered revisions (`MAS-Q-2026-001-R2`); issue, accept (creates a client from a lead and optionally a project) and decline.
- Invoices: advance, milestone and final, billed against an accepted quotation or standalone; customer advance applied to later invoices.
- Payments: partial and multi-invoice allocation, overpayment held as a customer advance, receipts, reversal.
- Credit notes against an issued invoice, with the unapplied remainder applied to another invoice or refunded.
- Outstanding balance, part-paid and overdue state on every invoice, derived from the ledger.
- Live preview in the editor and the issued detail view. The preview, the stored snapshot and the PDF are produced by the same renderer.
- Company profile, bank details, prefixes, validity and payment terms, default terms and footer.

## Accounting rules

| Event | Journal |
|---|---|
| Quotation issue, accept, decline | None. Quotations carry no accounting. |
| Advance invoice | Dr 1100 Receivables / Cr 2200 Customer advances (a liability, not revenue) |
| Milestone or final invoice | Dr 1100 (amount due) and Dr 2200 (advance applied) / Cr 4000 Revenue. A final invoice recognizes `total − milestones already billed`. |
| Customer payment | Dr cash or bank / Cr 1100 (allocated, settled against each invoice's receivable line) and Cr 2200 (any excess) |
| Credit note | Dr 4000 Revenue (Dr 2200 for an advance invoice) / Cr 1100, settled up to the invoice residual; any remainder is a customer credit |
| Refund of credit | Dr 1100 / Cr cash |
| Void, payment reversal | Reversing entry through `ledger.reverse` |

Invoice state (draft, issued, part paid, paid, overdue, void) is derived from the ledger residual of the invoice's receivable line, so documents and ledger cannot disagree. VAT stays disabled. AED is the only currency. Seeded financial transactions: none.

Safeguards: one atomic transaction per command under the finance lock; idempotency keys; unique `documents.event_id`; allocation checks that cannot exceed the open residual; period locking inherited from the gateway; the generic finance reverse route refuses events that belong to billing documents or payments.

## Document design

`backend/docrender.py` renders one A4 HTML page from the issued snapshot and reproduces the approved reference: logo from the brand kit, dark-green and brass accents, service table with complimentary pill and struck-through gross, amount in words, summary, terms, bank details, acceptance block and the dark-green footer band. Invoices, receipts (applied-to table, RECEIVED stamp) and credit notes share the language. Long descriptions wrap, table headers repeat on every page and the footer prints on every page (checked on a four-page sample). No client, company or bank detail is hardcoded: bank, contact and terms come from the company profile.

PDFs are printed by `scripts/print_pdf.mjs` (Node, Playwright, the local Microsoft Edge engine). The first PDF of an issued document is cached in `.local/documents/{id}.pdf` and its SHA-256 stored; later downloads return identical bytes.

**Font:** Inter (SIL Open Font License, files in `backend/assets/fonts`) is embedded as a stand-in. The brand's own face is not bundled because its licence was not confirmed; replace the four TTFs once the founders supply licensed files. See [NOTICE](../backend/assets/fonts/NOTICE.txt).

## Migration

`0007_billing` is additive: `company_profile` (one neutral row), `documents`, `document_lines`, `payments`, `payment_allocations`, `document_events`. Triggers freeze issued documents and lines and make payments, allocations and events append-only. Only `client_id` and `counterparty_id` may be set once from NULL (acceptance converts a lead). Backups: `.local/backups/*-pre0007-*.sql`. Downgrade is refused while documents or payments exist; downgrade to 0006 and re-upgrade were verified on the test schema.

## Verification

- Pytest: 101 passed (84 earlier + 11 billing + 6 reports). Billing tests reconcile raw journal sums for a golden cycle (quotation 2,083.00, advance 416.60, final, payments), overpayment, credit note, refund, void, payment reversal, permissions, duplicate and concurrent payments, closed periods, immutability and snapshot freezing, PDF and escaping.
- Vitest 22, Playwright 12 (all earlier specs plus `zbilling.spec.ts`), TypeScript, ESLint and the production build pass. Suites ran sequentially.
- The browser workflow drives Lead → Enquiry → Quotation (live preview) → Acceptance → Project → advance invoice → payment → final invoice with advance applied → payment → Reports, and checks AED deltas: invoiced 3,250.00, revenue recognized 2,450.00, cash 2,450.00.
- Screenshots: [phase5](screenshots/phase5/). Synthetic sample PDFs and previews (fictional client and bank): [samples](samples/), regenerated with `.venv\Scripts\python.exe scripts/sample_documents.py`.

## Limitations and open risks

- Client and project pickers list the first 100 records; a searchable picker is needed beyond that.
- PDF output needs Node, Playwright and Edge on the host. Production hosting must provide a supported Chromium.
- Inter is a stand-in font (see above). Arabic text is not typeset.
- Quotation revisions supersede the previous issued one; acceptance of a superseded revision is refused.
- No email delivery. Documents are downloaded and sent by the founders.
- Credit notes need the invoice to be issued; there are no standalone credit notes.
