# Final refinements before Phase 7

Completed 3 December 2026, local only. Nothing is deployed, the public website is untouched and Phase 7 has not started. Stop here for founder review.

## 1. Founder onboarding

- Exactly four active accounts: **shahin@masaraai.com** (Shahin, Co-founder), **fahim@masaraai.com** (Fahim, Co-founder), **abner@masaraai.com** (Abner, Co-founder) and **hafiz@masaraai.com** (Hafiz, Co-founder & CEO). Shahin holds the only finance seat; the other three read finance and submit expense requests. Nobody has a technical administrator flag or designation.
- All four share one initial password, stored only in `.local/private/founder-initial-password.txt`. It is not written in any committed file. Each founder changes it in **Settings → Change password** (12+ characters, not the current or initial password, not containing the email name). Changing it signs out that account's other sessions.
- Migration **0008** (additive): `users.title`, `users.password_initial` and the `change_password` DEFINER procedure. Dumps were taken first (`.local/backups/*-pre0008-refinements-*.sql`, not committed).
- Retired: Nora, Amir, Leila, Omar (@masara.test) and every other login. They are inactive with their sessions revoked; leads, assignments, events and audit history are preserved. The synthetic accounts live only in the isolated test schema.
- **Production gate:** `scripts/preflight.py` fails while any active account still has the initial password, a technical admin exists or the seat holder is wrong. It currently reports the four initial-password blockers, as intended, until the founders change them. **Before production every founder must set a unique password.**
- `scripts/verify_founders.py` signed in as each founder against the running local API: identities and titles, no admin, finance write refused for the three read-only founders (income posting and invoice creation both 403), reading requests and reports allowed, and the four old accounts refused. All checks passed.

## 2. Fonts and branding

- Inter was replaced by **DM Sans 400/500/600/700** in quotations, invoices, receipts, credit notes and reports. Files, the SIL OFL licence and a notice are in `backend/assets/fonts/dm-sans`; the fonts are embedded in the HTML and the PDFs (checked: DM Sans present, Inter absent) and nothing is fetched at render time. The licence is the one published with the fonts; no other font licence was assumed.
- The approved quotation design is unchanged: Masara AI logo from the brand kit, dark green and gold accents, service table, financial summary and footer. Regenerated samples (`docs/samples`: quotation, invoice, receipt, credit note, a four-page quotation and a report) were viewed in Edge. One layout fix came out of that review: an invoice's bank details used to fall alone onto a second page; without a signature block they now sit in two columns and the invoice fits one page. Long quotations still repeat headers and keep the footer on each page.

## 3. Remaining improvements

- **Searchable pickers.** A debounced, server-searched, paginated picker (`AsyncSelect`, 20 per page with *Load more*) replaced every 100-record list: client, lead, project and customer pickers in quotations, invoices, payments and finance forms, journal-line projects, accepted-quotation linking, the project quick-task, the time log and the report timeline.
- **Documents module.** `GET /documents-hub` indexes quotations, invoices, receipts and credit notes, CRM attachments, project files and finance evidence, with search, source and date filters, pagination, parent links and download links. It lists metadata only; downloads still run through each owner's permission checks, finance sources need finance read access and another founder's draft request files stay hidden. CRM attachments carry no date, so a date range excludes them (documented in the screen). The "Planned" page and its placeholder text are gone, and navigation shows Documents as live.
- **Test isolation.** The browser runner now empties the test books before every spec file, so specs no longer depend on one another's data or order. `zbilling.spec.ts` is back to `billing.spec.ts`.
- **Linux PDF compatibility.** The renderer selects its engine from the environment: Edge on Windows, Playwright's Chromium elsewhere, with `MASARA_PDF_BROWSER_PATH`, `MASARA_PDF_CHANNEL` and `MASARA_PDF_NO_SANDBOX=1` overrides and a dry-run mode that tests assert on. Dependencies are pinned in `tools/pdf` (`npm ci`, then `npx playwright-core install chromium`). A real Linux host was not available here, so the Linux path is verified by launch-option tests, not by printing on Linux.
- **Company profile and document settings.** The profile now validates email, website, IBAN (structure and check digits, 23 characters for the UAE), SWIFT/BIC and requires four distinct number prefixes. Existing issued documents keep the details frozen in their snapshots.
- **Obsolete placeholders.** The Planned module page, its plan text and the "first 100 records" limitation were removed.

## 4. Verification (run sequentially)

| Check | Result |
|---|---|
| Pytest | 111 passed |
| Vitest | 23 passed |
| Playwright (Edge, one spec file at a time on freshly emptied books) | 12 passed |
| TypeScript, ESLint, production build | clean |
| Financial integrity | the Phase 4–6 golden AED reconciliations still pass (billing, reports and ledger suites) |
| Founder authorization | pytest suite plus the live `verify_founders.py` run: all passed |
| Responsive layouts | desktop, tablet and mobile captures for the dashboard, billing, settings and the new Documents screen |

Screenshots: `docs/archive/screenshots/phase5`, `phase6` (including `documents-1440.png` and `documents-390.png`). Phase 2–4 captures were restored to their reviewed versions.

## Limitations and decisions for the founders

- The shared initial password must be replaced by four unique passwords before production; preflight enforces it.
- Linux PDF printing is covered by tests of its configuration but has not been run on a Linux machine.
- On a phone the Documents table scrolls sideways, so the Download button sits off screen until scrolled.
- CRM attachments have no upload date and cannot be filtered by date.
- Company bank details, the cutover date, opening balances and the VAT policy are still for the finance founder to enter.
- Phase 7 needs separate approval.
