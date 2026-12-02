# System architecture

MASARA OS is a single-company modular monolith. One FastAPI application owns one private InnoDB schema. A React client uses the same versioned HTTP API for all ERP actions. Sales conversion, invoicing and journal posting can therefore commit related changes in one database transaction. Four founders can run this locally without a broker, a search cluster or separately deployed domain services.

## Runtime and trust boundaries

```mermaid
flowchart TD
  B["Browser"] --> E["Existing site edge · capability to verify"]
  E -->|"existing website paths"| W["Public site and its own APIs"]
  E -->|"/admin and /admin/*"| S["ERP static build and scoped SPA fallback"]
  E -->|"/api/erp/v1/*"| A["FastAPI modular monolith"]
  S -. "authenticated requests from browser" .-> A
  A --> DB[("Private MySQL · InnoDB")]
  A --> F[("Private file volume or object store")]
  J["Scheduled command · same code and release"] --> DB
  J --> F
  J --> P["Restricted PDF renderer"]
  J --> M["Approved reset mail transport"]
  K["Backup operator"] --> DB
  K --> F
  K --> V["Encrypted off-server snapshots and logs"]
```

Use Vite with base `/admin/`, React Router with basename `/admin`, TypeScript, semantic Tailwind tokens, shadcn/ui component primitives and Recharts. FastAPI validates commands with typed models. SQLAlchemy sessions wrap use cases, Alembic versions schema changes. Compose defines the local proxy, static frontend, API, MySQL, private files and a scheduled process using the same backend image. Staging validates WeasyPrint and its native typography dependencies. Keep a small, pinned renderer interface so a verified alternative can produce the same frozen document. [WeasyPrint runtime requirements](https://doc.courtbouillon.org/weasyprint/stable/first_steps.html)

## Module ownership and allowed dependencies

| Module | Owns | Calls or reads |
|---|---|---|
| Identity and policy | Users, credentials, sessions, protected designation and capability evaluation | Trusted session and DB data. Other modules call its policy functions. |
| CRM | Enquiries, leads, contacts, parties, follow-ups and activity | Identity. Publishes party data for snapshotting. |
| Sales | Quote family, revisions, item pricing and installment schedules | CRM, identity, finance-owned effective tax policy through a read interface. |
| Delivery | Projects, membership, milestones, tasks, comments, work logs and time | Identity and CRM. Conversion coordinator supplies an accepted quote revision. |
| Accounts | Financial events, approvals, chart, settings, posting, settlements, periods and reconciliation | Identity, authorized commercial snapshots and project IDs. Sole owner of journal writes. |
| Documents and notifications | File intake, generated artifacts, job claims, reminders and delivery | Read-only source snapshots and parent access policies. Jobs can never approve or post. |
| Reporting and search | Read queries, metric definitions, filtered result and export projections | Authorized views of owning modules. No shadow balances or separate data warehouse. |
| Application coordinators | Lead conversion, accepted quote to project, stage to invoice and post-then-render | Call module services in a shared unit of work. Modules do not import coordinators. |

Organize server code by domain with HTTP adapters, application services, persistence and tests alongside each module. Shared code is limited to identifiers, currency/date types, unit of work, policy interfaces and audit/job infrastructure. Frontend routes compose domain features around shared form, table, chart and navigation primitives. Migrations have a single linear release order. New tables and command permissions belong to an owning module.

## Request and failure boundaries

1. Edge routes the ERP API ahead of website fallbacks. Server resolves an opaque session, validates CSRF on mutations, evaluates operation and record scope, then parses allowlisted fields.
2. The command opens one transaction. Inside it, recheck volatile authority, period and source state under locks, validate version or idempotency, persist business and audit rows and enqueue any necessary job. A rollback releases the whole change. The API returns the committed resource identity.
3. A same-release runner polls due jobs, leases a bounded batch and retries with backoff after a lease expires. Each job has a unique logical key, an attempt limit and a visible failure state. Side-effect handlers must tolerate replay. PDF/file/report failures surface beside the source document. They never create a second invoice.
4. A report request uses a read-only consistent snapshot for headings, rows and totals. Export jobs record effective filters, scope and data cutoff. For an exportable preview, the client creates a report snapshot. Materialize its authorized rows, dimensions, totals and scope in private storage or a bounded job payload under one consistent read. Preview and export resolve that same frozen dataset. Delete expired exports and reauthorize downloads.
5. Global search starts with scoped indexed SQL queries (exact document number, client name, lead title and project code). Return a handful of authorized results per module. Add ranking or caching only after measured need. Caches must include principal, scope and period.

## Data and operational boundaries

- Dedicated API credentials, schema, file root, session key, log stream, worker credentials and backups. Prohibit connections from the public website database user to ERP data. Store file metadata in MySQL and opaque immutable bytes in private storage.
- The public site and ERP share a browser origin at the requested URLs. Check the public site's scripts, service worker scope and compromise impact before enabling production path routing. The isolated namespaces protect routing and persistence. Browser-origin risk needs separate review in [security design](SECURITY_DESIGN.md).
- Authentication, document access and journal commands fail closed on unavailable dependencies. A reporting error renders an error state. A notification backlog may delay a reminder without blocking a posting.
- Version HTTP under `/api/erp/v1/`. Use additive schema/API migrations, explicit business dates and deterministic decimal serialization. Never place session tokens or finance authority in frontend storage.
- Use the same built artifacts in staging and production, with host-specific secrets injected at runtime. Measure API latency, deadlocks, job lag, disk use and last successful restore. Scale workers/read indexes before considering distributed services.

## Workspace evidence and limits

The workspace inventory found the nested raster brand kit and an empty `.dist` directory. No local public-site source, proxy rules, database configuration, deployment manifest or font binaries were present. The referenced public URL could not be inspected through the available public-page reader. Hosting technology, ownership of `/admin` and compatibility with Python, MySQL or containers are unknown. See the [deployment decision tree](DEPLOYMENT_PLAN.md) before selecting a production topology.
