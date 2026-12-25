# Student Comprehensive Evaluation & Conduct Credit Management System

A four-role web application for Chinese university comprehensive evaluation:

1. A student submits a bonus-point application with evidence.
2. The class representative performs the first-tier review.
3. The advisor performs the second-tier review and can confirm, adjust, reject or return the tier-1 decision.
4. The system computes weighted, capped totals, ranks students inside their class and major, and exports the results to Excel.

The repository contains the complete implementation of the five work packages in `PROMPT_FOR_HARNESS (1).md`:

| Work package | Delivered |
|---|---|
| WP1 two-tier review | Scoped queue, stats, approve / reject / return, batch approve, optimistic locking, comment validation, audit trail, `ReviewQueue.vue` with tier switch and tier-1 outcome in the tier-2 drawer |
| WP2 base scores, deductions, import | Base-score grid, upsert, Excel template, EasyExcel import with header validation and row errors, deductions CRUD, `BaseScores.vue`, `Deductions.vue` |
| WP3 scoring / ranking / breakdown | Category caps and weights from the database, `student_term_result` upsert, window-function `RANK()` for class and major, itemised breakdowns, term lifecycle, published-term freeze, `Ranking.vue`, `MyResult.vue` |
| WP4 Excel export | Styled class-ranking workbook and individual student report with merged titles, borders, widths and numeric cells; numbers come from the same stored results as the ranking screen |
| WP5 dashboard statistics | Status counts, average score, score distribution per class, bonus category pie, status funnel; ECharts on the dashboard |

## Tech stack

- Backend: Spring Boot 3.2.5, Java 17, MyBatis-Plus 3.5.7, MySQL 8 (JDBC; final verification on MySQL 8.4.9 LTS, SQL compatible with 8.0), JJWT 0.12.5, EasyExcel 3.3.4, Apache POI (transitive), BCrypt from `spring-security-crypto`.
- Frontend: Vue 3, Vite 5, Element Plus, Pinia, vue-router (hash history), axios, ECharts.
- Database: MySQL 8. The local demo runs MySQL 8.4.9 LTS; the schema uses foreign keys, DECIMAL points, uniqueness constraints and window functions.
- Uploads: local disk under `./uploads`, served as `/uploads/**`; images and PDF only, maximum 10 MB per file.

## Roles and data isolation

| Role | What the role can see and do |
|---|---|
| `STUDENT` | Own applications, resubmission, own result, own class ranking, own report export |
| `REP` | Tier-1 queue for the one class linked through `class_info.rep_user_id`; approve / reject / return; own-class ranking and export |
| `ADVISOR` | Tier-2 queue, base scores, deductions, ranking and export only for classes linked through `advisor_class` |
| `ADMIN` | Organization, accounts, terms, categories, rules, both review tiers, all classes, calculation, publication, statistics, audit logs |

`DataScopeService` is the single ownership/class-scope entry point. The JWT interceptor re-reads the current role and enabled status from `sys_user` on every request, so changing a role, disabling an account or reassigning a class takes effect immediately, even with an old token.

## Repository layout

```text
.
├── backend/                       Spring Boot application
│   ├── pom.xml
│   └── src/main/java/com/campus/evaluation/
│       ├── common/                R<T>, PageResult<T>, BizException, enums, UserContext, exception handler
│       ├── config/                WebConfig, MybatisPlusConfig, PasswordConfig
│       ├── security/              JwtUtil, AuthInterceptor, @RequireRole
│       ├── entity/                MyBatis-Plus entities (14 core + term status transition)
│       ├── mapper/                BaseMapper interfaces and mapper XML
│       ├── dto/                   request bodies
│       ├── vo/                    response objects
│       ├── service/               Auth, Org, Term, Category, Rule, Application, Review,
│       │                          BaseScore, Deduction, Result, Export, Stats, Audit, File,
│       │                          DataScope
│       └── controller/            REST endpoints
├── frontend/                      Vue 3 + Vite 5 application
│   └── src/
│       ├── api/                   one axios module per domain
│       ├── components/            StatusTag, AttachmentPreview
│       ├── layout/                MainLayout with role-aware navigation
│       ├── router/                hash router and role guard
│       ├── stores/                Pinia auth store
│       ├── views/                 Login, Dashboard, student / review / data / result / org / rules / audit
│       └── utils/                 constants, formatting, download helpers
├── sql/
│   ├── 01_schema.sql              14 core tables
│   ├── 02_seed.sql                demo accounts, data, pending applications and published-term results
│   └── 03_migration_review_workflow.sql
│                                  term_status_transition + allowed term transitions
├── docs/
│   ├── api.md                     endpoint reference
│   ├── verification.md            commands and results actually exercised
│   ├── diagrams/                  architecture, ER, state machines, review sequence
│   ├── screenshots/               UI captures from the running application
│   ├── ai_chat_screenshots/       two live captures of the AI coding session
│   ├── samples/                   example ranking, report and base-score template workbooks
│   ├── Project_Report.docx        project documentation and report
│   ├── Presentation.pptx          final defense slides
│   ├── Project_Overview.pdf       six-page defense handout (source: .docx)
│   ├── Defense_Guide.pdf          private rehearsal guide and Q&A bank (source: .docx)
│   └── AI_Chat_Screenshots.pdf    live DeepSeek Harness chat captures (source: .docx)
├── tools/                         seed generator, diagram generator, smoke-test scripts
├── AI_USAGE_LOG.md
└── README.md
```

## Quick start

### 1. Prerequisites

- JDK 17
- Maven 3.9+
- MySQL 8.0+
- Node.js 18+ and npm (Node 24 was used locally; pnpm 11 is also supported)
- Git (optional, for the commit history)

### 2. Initialize the database

Run the scripts in this order. The migration must run after the seed.

```bash
mysql -uroot -p < sql/01_schema.sql
mysql -uroot -p < sql/02_seed.sql
mysql -uroot -p < sql/03_migration_review_workflow.sql
```

`01_schema.sql` creates the `student_evaluation` database and 14 tables. `02_seed.sql` inserts the demo data. `03_migration_review_workflow.sql` creates `term_status_transition` and the allowed term-state transitions.

### 3. Run the backend

The defaults in `backend/src/main/resources/application.yml` expect `root` / `root` on `localhost:3306`. Override with environment variables.

```bash
cd backend
export DB_URL='jdbc:mysql://localhost:3306/student_evaluation?useUnicode=true&characterEncoding=utf8&serverTimezone=Asia/Shanghai&useSSL=false&allowPublicKeyRetrieval=true'
export DB_USERNAME=root
export DB_PASSWORD=root
export JWT_SECRET='replace-with-a-random-secret-of-at-least-32-bytes'
mvn -q -DskipTests compile
mvn -q -DskipTests package
java -jar target/student-evaluation-1.0.0.jar
```

The API base URL is `http://localhost:8080`. Uploaded files are stored in `./uploads` relative to the working directory (normally `backend/uploads`).

### 4. Run the frontend

```bash
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173`. Vite proxies `/api` and `/uploads` to `http://localhost:8080`.

Production build:

```bash
npm run build
```

The repository also contains `pnpm-lock.yaml` and `pnpm-workspace.yaml`; the same scripts work with pnpm.

### 5. Demo accounts

Every account uses password `123456`.

| Username | Role | Assignment |
|---|---|---|
| `admin` | ADMIN | All data |
| `advisor1` | ADVISOR | Computer Science 2401 and 2402 |
| `advisor2` | ADVISOR | Software Engineering 2401 |
| `rep1` | REP | Computer Science 2401 |
| `rep2` | REP | Computer Science 2402 |
| `rep3` | REP | Software Engineering 2401 |
| `student1` … `student4` | STUDENT | Computer Science 2401 |
| `student5`, `student6` | STUDENT | Computer Science 2402 |
| `student7`, `student8` | STUDENT | Software Engineering 2401 |

The seeded categories use base weights `0.60 / 0.25 / 0.15`, bonus caps `20 / 30 / 10`, and a direct-sum deduction category. All numbers are editable in the **Evaluation Setup** pages; no scoring number is hard-coded in the Java code.

## Run in Visual Studio Code

The folder includes `.vscode/tasks.json`. Open the folder in VS Code and press `Ctrl+Shift+B` (or choose **Terminal → Run Task → Project: Run all services (DB + backend + frontend)**). The default task:

1. Starts the installed local MySQL 8.4 LTS server on port 3306 if it is not already running.
2. Starts the Spring Boot API on port 8080.
3. Starts the Vite dev server on port 5173.
4. Opens `http://127.0.0.1:5173/#/login` in the browser.

Use **Project: Stop all services** to stop them. To run each layer in its own terminal/window, use **Frontend: Run Vue + Element Plus dev server**, **Backend: Run Spring Boot**, **Database: Open MySQL Workbench**, and **Database: Open MySQL shell**. The MySQL shell task lists the tables in `student_evaluation` and opens the MySQL 8.4 prompt in a VS Code terminal. **Backend: Compile**, **Backend: Package** and **Frontend: Build** are also available in the Run Task list.

For the final defense, **Defense: Reset demo data and open app** runs `tools/reset-demo.ps1`. It executes `01_schema.sql`, `02_seed.sql` and `03_migration_review_workflow.sql`, checks the seed counts (14 users, 12 applications, 8 results, 12 transitions), then starts MySQL, the backend and the frontend and opens the login page. The reset is destructive to current demo data; use it before the defense, not in the middle of a run you want to keep.

The VS Code tasks call `tools/run-demo.ps1`, `tools/stop-demo.ps1` and the `tools/build-*.ps1` scripts. They use the installed MySQL 8.4 LTS server at `C:\Program Files\MySQL\MySQL Server 8.4` with the project data directory under `.tools/mysql-data`, plus the local JDK 17, Maven 3.9.9 and Node toolchain. On another machine, follow the standard Quick Start setup and run the commands from your own terminal. The Java Extension Pack, Spring Boot Extension Pack and Vue (Official) are installed for editing, the Spring Boot Dashboard and F5 debugging. The workspace settings point the Java/Maven tooling at the local `.tools` JDK 17 and Maven so those tools use the same toolchain as the tasks. The Spring Boot Actuator endpoint `/actuator/health` is enabled for the dashboard, and `.vscode/launch.json` provides a **Run and Debug** configuration that uses the same backend working directory and default MySQL connection.

## MySQL Workbench

The local setup includes MySQL Server 8.4 LTS and MySQL Workbench 8.0.47 (MySQL Workbench 26.10 requires Windows 11, so the Windows 10-compatible 8.0.47 build is used). In Workbench, create a connection with host `127.0.0.1`, port `3306`, user `root`, password `root`, and default schema `student_evaluation`. The VS Code task **Project: Run all services** starts this MySQL server before the API.

## Demo workflow

The seed has two terms:

- `2025-2026-2` — `PUBLISHED`, with eight calculated results.
- `2026-2027-1` — `OPEN`, with base scores, deductions, approved history, pending tier-1/tier-2 applications and a returned application.

A full review-and-export demo:

1. Log in as `student1` and open **My Applications**. Submit a bonus application while the term is `OPEN`.
2. Log in as `rep1`. The tier-1 queue shows only applications from Computer Science 2401. Approve with points or reject/return with a mandatory comment. A tier-1 approval moves the row to `PENDING_L2` and records the recommended points.
3. As `admin`, open **Evaluation Terms** and move `2026-2027-1` from `OPEN` to `REVIEW_L1`. This is when tier-2 review unlocks.
4. Log in as `advisor1`. The tier-2 queue shows only advised classes and includes the tier-1 decision. The advisor can confirm the points, adjust them within the rule range, reject, or return an application that tier 1 already approved.
5. As `admin`, move the term from `REVIEW_L1` to `REVIEW_L2`, then use **Calculate results** (on the Ranking page or Terms page). The term becomes `CALCULATED`; results and ranks are stored.
6. Inspect **Ranking**, a student's **My Result**, and **Export class ranking** / **Export my report**.
7. As `admin`, publish the term. Submission, review, base/deduction edits and recalculation are now rejected with 409 and each rejected attempt is written to `audit_log`. To change a published term, move it back through the allowed transitions; the reopen transition is audited.
8. A new approval after reopening followed by **Calculate results** rewrites the affected results and re-ranks consistently.

Term stage rules enforced by the backend:

| Phase | Submissions | Tier-1 actions | Tier-2 actions | Calculate |
|---|---|---|---|---|
| `OPEN` | yes | yes | no | no |
| `REVIEW_L1` | no | yes | yes | no |
| `REVIEW_L2` | no | no | yes | yes |
| `CALCULATED` | no | no | no | reopen first |
| `PUBLISHED` / `ARCHIVED` | no | no | no | no |

Tier-1 is also allowed while the term is `OPEN`, so a class representative can review before the administrator moves the term to `REVIEW_L1`. The `term_status_transition` table is the source of truth for manual status changes; `CALCULATED` can only be set by the results endpoint.

## Mid-term change requests

The instructor-supplied mid-term change document added two requirements for this topic:

- **CR-6A — Category Point Cap:** category caps are configurable and enforced; **My Result** now shows both the raw sum and the capped score. The cap fields use an amber **CR-6A** banner and amber values, and rows are shaded when the cap binds.
- **CR-6B — Review Audit Trail:** the append-only review log shows both Class Representative and Advisor decisions, comments and timestamps to the student. Tier 1 and Tier 2 are colour-coded blue and green in the student timeline.

The colour-highlighted screens are in [08_student_result.png](docs/screenshots/08_student_result.png) and [10_student_review_trail.png](docs/screenshots/10_student_review_trail.png). The full requirement-to-evidence record is in [docs/change_requests.md](docs/change_requests.md). The database was already designed with `evaluation_category.max_score` and `application_review_log`, so no new migration was required.

## Key implementation details

- **Uniform API envelope**: every controller returns `R<T>` with `code`, `msg`, `data`; successful calls use `code = 200`. Business errors use `BizException` and the matching HTTP status (`400`, `401`, `403`, `404`, `409`, `500`).
- **JWT**: HS384/HS256 token signed from the `app.jwt.secret`; token claims are replaced by a live `sys_user` read in `AuthInterceptor`, then `@RequireRole` checks the role.
- **Optimistic locking**: every review decision updates with `WHERE id = ? AND version = ? AND status = ?`; zero affected rows returns `409 This application was already processed by someone else`.
- **Review rows**: every decision writes one `application_review_log` row and one `audit_log` row. Batch approval is a single transaction; an out-of-scope or non-pending id rolls the whole batch back and returns the failing id in the error message.
- **Duplicate applications**: `UNIQUE (student_id, term_id, rule_id)` plus a service check; a returned application can be edited and resubmitted on the same row, incrementing `version`.
- **Scoring**: `category_capped = min(sum(base or approved bonus), max_score)`, `base_total = Σ(capped × weight)` over BASE, `bonus_total = Σ(capped × weight)` over BONUS, `deduction_total = Σ confirmed deductions`, `final_score = max(0, base + bonus − deduction)`. Contributions are rounded to 2 decimals with `HALF_UP`, and totals are the sum of those rounded contributions, so the stored JSON breakdown, ranking screen and workbook agree exactly.
- **Ranking**: computed with MySQL window functions, `RANK() OVER (PARTITION BY class_id ORDER BY final_score DESC, base_total DESC, student_id ASC)` and the same for `major_id`. The tie-break is also stated in the ranking UI and in the ranking workbook.
- **Excel import**: EasyExcel; the header must match the template exactly or the whole file is rejected; unknown student numbers and out-of-range/non-numeric scores are returned as row errors with the Excel row number, never a 500.
- **File uploads**: `/api/files/upload` accepts images and PDF only, stores UUID filenames under `./uploads`, and exposes them at `/uploads/**`. Attachment URLs returned by clients are validated against that directory. Base-score upserts/imports and deduction creates/deletes are blocked for `PUBLISHED` and `ARCHIVED` terms, with an audit row on the blocked attempt.
- **Audit**: all state changes write `audit_log` with before/after JSON; blocked attempts use a `REQUIRES_NEW` audit entry so they survive the rollback that the business exception triggers.

## Documentation

- [API reference](docs/api.md)
- [Verification record](docs/verification.md)
- [Project report (Word)](docs/Project_Report.docx) · [PDF](docs/Project_Report.pdf)
- [Presentation slides (PowerPoint)](docs/Presentation.pptx) · [PDF](docs/Presentation.pdf)
- [Project overview handout (PDF)](docs/Project_Overview.pdf)
- [Defense rehearsal guide and Q&A bank (PDF)](docs/Defense_Guide.pdf) — private preparation copy
- [AI chat screenshots and evidence (PDF)](docs/AI_Chat_Screenshots.pdf)
- [Mid-term change record (CR-6A / CR-6B)](docs/change_requests.md)
- [AI usage log](AI_USAGE_LOG.md)
- [Design diagrams](docs/diagrams/)
- [UI screenshots](docs/screenshots/)
- [Example exported workbooks](docs/samples/)

Convenience copies of the Defense Guide, Project Overview and AI Chat Screenshots (PDF and editable Word) are also at the repository root; the versions under `docs/` remain the linked canonical copies.

## Verification

The project was verified with:

- `mvn -q -DskipTests package` (and `mvn -q -DskipTests compile`) — passed.
- `npm run build` — passed (Vite 5 production build).
- `tools/smoke_review.mjs` — 81 API checks passed, including isolation, comment validation, duplicate/resubmit, batch rollback, concurrent approvals (200 + 409), term-stage gating, calculation, ranking, export and published-term blocking/auditing.
- `tools/smoke_excel.mjs` + `tools/validate_excel.py` — mixed import returned 2 successes and 2 row errors; wrong header was rejected; 39 workbook checks passed, including numeric cells, merged titles, totals equal to the API ranking values and the deterministic tie-break.
- `tools/smoke_crud.mjs` — 27 organization/rules CRUD, class-student lookup, account search and file-upload checks passed.
- Headless Chrome UI smoke (`tools/ui_smoke.mjs`) — all nine pages loaded without uncaught exceptions or console errors. The CR-6A/CR-6B colour highlights were verified in the same run and in a separate student review-trail capture.
- Mid-term checks (`tools/verify_midterm.mjs`) — 10/10 CR-6A (raw vs capped) and CR-6B (two-tier audit trail) checks passed.

The local verification environment used JDK 17.0.21, Maven 3.9.9, Node 24.21 and MySQL 8.4.9 LTS on port 3306. Earlier environment notes referred to a MariaDB compatibility run; the database is now running on real MySQL 8. See the verification note in `docs/verification.md`.

A pre-defense requirements recheck on 24 December 2026 re-ran the Maven compile and Vite production build (both pass), exercised the new reset script (14 users, 12 applications, 8 results, 12 transitions) and re-ran the read-only mid-term check (10/10 passed). The functional and mid-term evidence above remains the recorded test evidence in `docs/verification_logs/`.

## Notes and limitations

- The JWT secret in `application.yml` is a demo value. Change `JWT_SECRET` in any shared or production deployment.
- The system has no email, notification or real-time channel; all state is pulled when a page or queue is opened.
- Results are recalculated synchronously for all current students of a term. The ranking recomputation uses SQL window functions, so it is fast for class-sized datasets; for very large universities an asynchronous batch job would be the next step.
- `ARCHIVED` is terminal in the seeded transition matrix. Only `PUBLISHED` terms have a documented reopen path in the UI.
- The sample workbooks in `docs/samples/` are static artifacts of the verification data; the running application generates its own files.
