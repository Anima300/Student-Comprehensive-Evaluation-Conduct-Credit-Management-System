# Verification Record

This document records what was actually built and exercised for the project. Full command logs are under `docs/verification_logs/`.

## Environment

| Component | Version used |
|---|---|
| JDK | 17.0.21.1 (Microsoft Build) |
| Maven | 3.9.9 |
| Node.js | 24.21.0 |
| npm / pnpm | npm 11 shim / pnpm 11.28.5 |
| Database server | MariaDB 10.11.6, MySQL-compatible, port 3307 |
| Chrome (headless UI check) | Google Chrome with CDP |

MySQL 8.0 was not installed on the verification machine. The schema, SQL, MyBatis queries and window-function updates are written for MySQL 8.0; a MySQL-compatible MariaDB 10.11.6 instance was used to run the database and the application end to end. A final run on a real MySQL 8.0 server is recommended before submission; the `sql/*.sql` files and the JDBC URL are the only environment-specific pieces.

## 1. Fresh database

The following scripts were executed, in order, on a clean `student_evaluation` database:

```sql
-- via the mysql/mariadb client
source sql/01_schema.sql;
source sql/02_seed.sql;
source sql/03_migration_review_workflow.sql;
```

Result: 14 users, 12 bonus applications, 8 calculated result rows for the published 2025-2026-2 term and 12 allowed term transitions. The same sequence was repeated before the final verification run.

## 2. Builds

| Command | Result |
|---|---|
| `mvn -q -DskipTests compile` | exit 0 (`docs/verification_logs/backend-compile-final.log`) |
| `mvn -q -DskipTests package` | exit 0; produced `backend/target/student-evaluation-1.0.0.jar` |
| `npm run build` | exit 0; Vite 5 built the production bundle (`docs/verification_logs/frontend-npm-build.log`) |

## 3. API smoke tests

`node tools/smoke_review.mjs` against a freshly seeded database: **81/81 checks passed** (`docs/verification_logs/smoke-review.log`). The suite follows the two-tier review, term lifecycle, base-score, deduction, calculation, ranking, export and audit paths, including:

- rep1 tier-1 queue contains only the class-1 pending application; rep1 gets 403 on a class-2 application;
- advisor1 sees only classes 1 and 2; advisor2 sees no class-1/2 rows; removing class 2 from advisor1 immediately removes its queue rows, and restoring it brings them back;
- reject/return with an empty comment returns 400; points outside the rule range returns 400;
- a tier-1 approval creates `PENDING_L2` with recommended points; a tier-2 approval produces `APPROVED` with frozen points;
- a duplicate `(student, term, rule)` is rejected; a returned application can be resubmitted and its version increments from 2 to 3;
- a batch containing an out-of-scope tier-2 id returns 403, names the failing id, and leaves the other application unchanged;
- two concurrent tier-1 approvals of application 6 produce exactly one 200 and one 409, and exactly one tier-1 approval review row;
- tier-2 approval is rejected with 409 while the term is `OPEN`; it succeeds after `OPEN → REVIEW_L1`;
- base-score upsert and deduction create/list/delete succeed;
- `REVIEW_L1 → REVIEW_L2` followed by `POST /api/results/calculate` produces `CALCULATED` and eight result rows;
- class/major rankings, `GET /api/results/me`, cross-class 403s and the student/major ranking restrictions are enforced;
- exports return `Content-Disposition` filenames; an advisor cannot export an unadvised class; students cannot read base scores;
- after publishing, submission, review and recalculation all return 409 and the audit queries find `SUBMIT_BLOCKED`, `APPROVE_BLOCKED` and `CALCULATE_BLOCKED` entries;
- the published term can be reopened at `REVIEW_L2`; a valid batch approval and recalculation then update the affected result;
- the final class-1 ranking has a tie on both final score and base total for student IDs 7 and 9, and the tie is ordered by student ID (ranks 2 and 3).

Representative curl commands for the same endpoints are listed at the bottom of [api.md](api.md). The automated suite uses Node's built-in `fetch` with the same URLs, JSON payloads and `Authorization: Bearer` header.

## 4. Excel round-trip

`tools/prepare_excel_tests.py` builds two workbooks from the downloaded template. `node tools/smoke_excel.mjs` uploads them:

- mixed workbook: 2 rows accepted and 2 row errors (`row 5`: `score out of range 0-100`; `row 6`: `unknown student number`); the rejected rows did not change stored scores;
- workbook with a wrong first header: rejected with HTTP 400 and `The file header does not match the template`.

`python tools/validate_excel.py` then compares the exported class-ranking and student-report workbooks against the ranking JSON produced by the API: **39/39 checks passed** (`docs/verification_logs/excel-validate.log`), including merged title ranges, headers, numeric cell types, totals equal to the API, the tie-break order on the screen and in Excel, and the category contribution sum.

## 5. Organization, rules and upload

`node tools/smoke_crud.mjs`: **27/27 checks passed** (`docs/verification_logs/smoke-crud.log`). It creates and deletes temporary majors, classes, student/advisor accounts, categories, rules and terms; verifies role/scope restrictions on class lists, class-student lookup and audit access; and uploads a PNG through `POST /api/files/upload`, fetches it back from `/uploads/<name>` and removes the temporary file.

## 6. UI verification

`node tools/ui_smoke.mjs` drives headless Chrome through the CDP protocol against the running Vite dev server and backend. It logged in through real tokens and captured:

- login
- admin dashboard with ECharts (bar, pie, funnel)
- admin ranking
- admin base-score grid
- admin terms page
- advisor tier-2 queue
- advisor tier-2 drawer showing the tier-1 decision
- student result breakdown
- student application list

Result: all pages rendered; **no uncaught page exceptions and no console errors** (`docs/verification_logs/ui-smoke.log`). Screenshots are in `docs/screenshots/`.

## 7. Acceptance criteria mapping

| # | Criterion | Evidence |
|---|---|---|
| 1 | Rep of class A cannot review class B through the API | `smoke_review` checks 18–19: direct approval/detail of class-2 application by rep1 → 403; tier-1 queue exposes only class 1 |
| 2 | Advisor sees only advised classes; reassignment is immediate | checks 6–9, 20–25: queue contents change immediately after removing/restoring class 2; `DataScopeService` reads assignments on each request |
| 3 | Duplicate award item rejected; returned one resubmits and increments version | checks 26–29: duplicate create → 400; resubmit application 10 → PENDING_L1 and version 3 |
| 4 | Two concurrent approvals: one success, one 409, one review row | checks 35–37: responses 200/409; tier-1 APPROVE log count is 1; `version` is 2 |
| 5 | Reject/return without comment is a validation error | checks 13–14: HTTP 400 |
| 6 | Recalculate after new approval updates the affected result | checks 73–79: result for student 12 rises by exactly 2.00 after batch approval and recalculation |
| 7 | Tie broken deterministically, identically on screen and in Excel | checks 80–81 and Excel validation checks 19–20: equal final/base totals, student-ID order, same order in the workbook |
| 8 | Published term blocks submission/review/recalculation and audits attempts | checks 65–72: all three blocked with 409; audit queries find the `_BLOCKED` entries; reopening works |
| 9 | Compile and build pass | section 2; logs in `docs/verification_logs/` |
| 10 | Drop DB, run 01 + 02 + migration, start app → working demo | clean reset performed before the final 81-check run; database scripts and backend started successfully |

## 8. Known environment note

MySQL 8.0 itself was not available locally. The verification server was MariaDB 10.11.6. The project targets MySQL 8.0 in `pom.xml`, `application.yml`, the SQL scripts and the documentation. The SQL features used (InnoDB, foreign keys, `utf8mb4`, `DECIMAL`, `ON DUPLICATE KEY UPDATE`, `RANK() OVER (...)`, `INSERT IGNORE`) are supported by MySQL 8.0. Before final submission, run the three SQL scripts and the smoke tests once against an actual MySQL 8.0 instance.
