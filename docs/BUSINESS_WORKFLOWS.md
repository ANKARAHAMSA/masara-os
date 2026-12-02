# Business workflows

Each transition below is a server command. A version check protects editable records, a durable idempotency key protects commands with side effects, and a business key protects against separate users creating the same commercial or financial outcome. The UI shows the current state, who can act next and any missing evidence.

## Identity and access

A custodian bootstraps four distinct founder identities in the isolated ERP, sets the finance seat and issues individual, expiring activation links. The credential owner sets the password. A successful login establishes a fresh session. Logout revokes it. Password reset returns the same public response for every address, consumes one token and revokes the user's sessions. Admins subsequently provision employees. Founder identity recovery and seat transfer follow the [permission matrix](RBAC_MATRIX.md).

## Enquiry to won or lost lead

| Step | Owner and input | Durable outcome and exception |
|---|---|---|
| Capture | Founder or assigned employee enters an enquiry, source, contact details and summary. | Match a verified existing lead/client or create a lead with initial and current owner. Preserve separate enquiries and their source keys. |
| Qualify | Owner updates stage, estimated value, meeting notes and next follow-up. | Append an activity on every stage/ownership change. Postponing a follow-up reschedules its reminder. Completing it suppresses pending reminders. |
| Convert | Owner chooses an existing verified party/contact or supplies new client details. | Lock lead, validate contact belongs to party, create/link party/contact and append one conversion with timestamp. Retries return the original result. Close only the automatic lead follow-up; founder-scheduled and meeting follow-ups stay open as post-sale work. |
| Lose | Owner records reason and decision date from an open stage. | Preserve lost history and close pending follow-ups. Historical cohort conversion uses the original conversion timestamp. Any new opportunity after a terminal outcome starts a new lead. |

Proposed stages are New → Qualified → Proposal → Negotiation, then Won (converted) or Lost. Direct transitions between open stages are permitted with recorded history. The project and quote don't require a lead when an existing client requests additional work.

## Quote to project and invoices

1. A founder selects the customer and prepares a draft with scope, work lines, discounts, tax treatment, validity, terms and advance/milestone/final allocations. Server preview computes exact AED amounts. Until seller policy is confirmed, previews carry a draft label.
2. Finance reviews legal details and schedule allocation, issues revision 1 and reserves the family number. Store frozen lines and labels. Enqueue branded PDF with series and revision. Rendering failure keeps the issue valid and offers artifact retry.
3. A founder may copy the current revision into a new draft. The existing offer remains actionable until finance issues its successor or the offer expires. Issuing a replacement marks the previous offer superseded atomically. Accept/reject and revision issue lock the family. An accepted family cannot issue another offer under the same agreement. Unaccepted expired/rejected offers can seed a later revision.
4. Finance records customer decision with date, channel, evidence reference or signed attachment. Accept only the current issued revision within validity. A late or changed agreement requires a new revision. A customer has no public login or executable acceptance link in V1.
5. A founder selects **Create project** on the accepted revision. Copy client, title, scope and milestones from frozen data, link source revision and assign owner. A duplicate command returns the existing project. The acceptance creates no journal.
6. Finance selects an unbilled accepted stage and reviews its invoice draft. Use the accepted line allocations exactly, check project/client identity and any delivery evidence, then issue/post atomically. If the tax point or tax policy legally differs from the quote, stop for documented finance review and an amended commercial agreement or approved adjustment. Never silently change the agreed price.
7. Project creation and invoice preparation can proceed independently. Both reference the same accepted revision. An active draft reserves the stage. Voiding an unissued draft releases that reservation under the stage lock while preserving the void draft's source and history. Issuance consumes the stage permanently. The same rule applies to approved expense requests. An additional agreed scope receives a separate stage/agreement or a separately authorized corrective source.

## Project delivery and weekly reporting

A founder creates a manual project or converts an accepted quotation, sets deadlines and assigns members. A project progresses from planned to active to completed, or is cancelled with reason. Completion requires a review of open tasks/milestones and explicit disposition. The project remains available for reports and final billing.

Project members move their tasks through To do → In progress → Review → Done, record blockers in comments/updates and attach project evidence. Founders manage all assignments and can reopen completed work with an activity entry. The board sends a version with each move. A stale version prompts refresh. Keyboard move actions and a grouped list offer the same transitions as dragging.

Each member upserts one daily update per project and local work date, covering completed work, tomorrow's plan and blockers. Optional time entries store positive minutes. Weekly reports group submitted updates by member/project and flag missing entries as “No update”. Never infer hours or completion when someone has no entry.

## Expenses, procurement and recurring requests

| State or action | Actor | Rule |
|---|---|---|
| Draft → submitted | Claimant | Provide payee, amount, category, date, purpose, optional project and private evidence. Edits to a returned request preserve review history. |
| Submitted → returned/rejected/approved | Finance | Record decision and reason where returned/rejected. Approved request is immutable and has no journal of its own. Only finance acts even on its own claim. Disclose self-approval in audit and report to the other founders. |
| Approved → recorded | Finance | Choose unpaid supplier/reimbursement bill (creates AP) or already-paid cash expense. Unique request source permits one originating event. Verify supplier invoice/reference or cash evidence before posting. |
| Unpaid → partial → settled | Finance | Post disbursement and allocate to that payee's AP lines. Derive status from residuals. A returned payment reverses through a new event. |
| Recurring occurrence | Scheduler → finance | Generate one request per (rule,scheduled date), even across restart. Catch up due dates, respect end date, require normal approval and posting every time. |

Finance can also enter a supplier bill directly for a verified invoice, or an immediate miscellaneous expense with purpose and evidence. Dedupe on external supplier identity/reference across both entry paths.

## Collections, credits and close

Finance records the bank account, party, stable receipt reference, received/effective dates, amount and allocations. Validate same-party open items and available amounts at commit. Post the receipt and generate a numbered receipt artifact. Overdue is calculated from due date and residual, so partial payments and credits immediately affect the list.

A credit note references original invoice lines and approved amounts. Apply it to unpaid AR where available. After full payment, retain the resulting customer credit and optionally refund with its own payment and settlement. Corrections require reason, source and open effective date. Reverse allocations and reconcile bank effects as described in [accounting design](ACCOUNTING_DESIGN.md).

Finance imports the statement, reviews duplicates, matches complete groups, records bank-only fees through the normal posting flow and signs off the reconciliation. Close a period only after the financial control checklist succeeds under the period lock. Drafts may be explicitly carried forward and revalidated before later issue. Historical documents, allocations and close evidence stay available.

## Files, reminders and exports

- Upload into quarantine with a parent and purpose. Verify file signature/size, scan, checksum and atomically publish metadata. A failed scan keeps access blocked. A receipt may attach to an expense request before approval. Official documents are versioned artifacts of an issued snapshot.
- A scheduled query finds due follow-ups, open invoices and active project milestones. Use an occurrence key built from source, due date, reminder type and recipient. Re-read current status and entitlement before delivery. Default recipients are the lead owner, finance founder for collections, and assigned project owner/member for deadlines. Internal notifications are the V1 channel. Enable external customer mail only after separate policy approval.
- User selects report, permitted scope and dates, reviews totals and requests PDF or XLSX. Freeze the same row set, filters and cutoff once. Render a private file, notify the requester and check current scope again on download. Expired files require a fresh export. Revoked access denies the old export.
- Global search, activity and notifications resolve links to their authorized parent. A user removed from a project cannot retrieve an old attachment or search result through retained history.
