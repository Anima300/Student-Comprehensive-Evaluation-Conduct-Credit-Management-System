# Verification Record

This document records what was actually built and exercised for the project. Full command logs are under `docs/verification_logs/`.

## Environment

| Component | Version used |
|---|---|
| JDK | 17.0.21.1 (Microsoft Build) |
| Maven | 3.9.9 |
| Node.js | 24.21.0 |
| npm / pnpm | npm 11 shim / pnpm 11.28.5 |
| Database server | MySQL 8.4.9 LTS, port 3306 |
| Chrome (headless UI check) | Google Chrome with CDP |

The final verification used MySQL 8.4.9 LTS (port 3306), not MariaDB. MySQL 8.4 is the current MySQL 8 LTS; the earlier MariaDB 10.11.6 compatibility run was replaced. All API, Excel, CRUD/upload and UI checks below were rerun on MySQL 8.4.9 after the switch. The SQL scripts and JDBC URL target the MySQL 8 family; the schema and SQL use features supported by both MySQL 8.0 and 8.4.

## 1. Fresh database

The following scripts were executed, in order, on a clean `student_evaluation` database:

```sql
-- via the mysql client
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

## 8. Environment note

The final verification bench is real MySQL 8.4.9 LTS on port 3306. Oracle's MySQL 8.0.43 installer URL was no longer available from the Oracle CDN when this environment was set up (the download path returned HTTP 404), so the current MySQL 8 LTS release was installed. The SQL features used (InnoDB, foreign keys, `utf8mb4`, `DECIMAL`, `ON DUPLICATE KEY UPDATE`, `RANK() OVER (...)`, `INSERT IGNORE`) are supported by MySQL 8.0 and 8.4. A MySQL 8.0 compatibility run remains a reasonable final check for the exact course wording.

## 9. Mid-term change verification (CR-6A / CR-6B)

The instructor's midterm document for topic 6 added CR-6A (category point cap) and CR-6B (complete review audit trail). The full record is in `docs/change_requests.md`.

- **CR-6A:** the stored breakdown exposes `raw`, `cap`, `capped` and `contribution`; the student page now shows both raw and capped values. A binding-cap test lowered the Competition Awards cap from 30 to 5, reopened the calculated term at `REVIEW_L2`, and recalculated; student 2 then showed raw 10.00, cap 5.00, capped 5.00. The seed was restored after the test.
- **CR-6B:** application 1 returns two chronological review rows for student1: tier 1 APPROVE by Wang Yu and tier 2 APPROVE by Dr. Chen, each with a comment and timestamp. The append-only review-log design already provided this; it was verified rather than rewritten.
- **Student-facing highlight:** My Result uses an amber CR-6A banner and pill, blue `Cap` values, amber `Capped` values and light-amber row shading when `raw > cap`. Application Detail uses a blue CR-6B banner, blue Tier-1 cards and green Tier-2 cards with matching tier tags. The computed colours were checked in the live page; see section 11.

`node tools/verify_midterm.mjs` — **10/10 checks passed** (`docs/verification_logs/midterm-change.log`). The binding-cap recalculation is recorded in `docs/verification_logs/midterm-cap-binding.log`; the database was reset to the seed after that test. The 81 API checks, 39 workbook checks, 27 CRUD/upload checks and nine UI pages were rerun after the change. An additional capture in section 11 verifies the colour-highlighted review trail.

## 10. Pre-defense recheck (24 December 2026)

- Re-ran the project build scripts: `tools/build-backend.ps1` (Maven compile) and `tools/build-frontend.ps1` (Vite production build) both exited 0.
- Re-ran the read-only `tools/verify_midterm.mjs` check against the running API: **10/10** CR-6A/CR-6B checks passed.
- Added and exercised `tools/reset-demo.ps1`: it ran `01_schema.sql`, `02_seed.sql` and `03_migration_review_workflow.sql` and verified the expected seed counts of 14 users, 12 applications, 8 result rows and 12 term transitions.
- Confirmed the API login endpoint responds and `/actuator/health` returned `UP`; the reset task ends by invoking the same run-demo login check used by the normal start task.
- No backend or functional application-code changes were made during that pre-defense recheck; the acceptance checks and mid-term records remained the functional verification. A later presentation-only colour-highlighting pass is recorded in section 11.
- Added the defense materials: `docs/Project_Overview.pdf` (six-page handout) and `docs/Defense_Guide.pdf` (private rehearsal guide), with editable DOCX sources in the same folder.
- Added `docs/AI_Chat_Screenshots.pdf`: two live captures of the DeepSeek Harness session, with session metadata, captions and a verification summary. The original 886×685 captures are under `docs/ai_chat_screenshots/`.

## 11. Mid-term colour highlighting (25 December 2026)

The student views were updated to make the CR-6A and CR-6B changes visually explicit without changing the scoring or review logic.

- **CR-6A:** added an amber banner/pill labelled `CR-6A` above the breakdown. `Cap` values are blue, `Capped` values are amber, and a row is shaded light amber with a `cap` tag when `raw > cap`.
- **CR-6B:** added a blue `CR-6B` banner above the review trail. Tier-1 decision cards are light blue with a blue left border; Tier-2 cards are light green with a green left border. Matching tags read `Tier 1 · Class Rep` and `Tier 2 · Advisor`.
- The Vite production build passed (`tools/build-frontend.ps1`; exit 0). The nine-page headless UI smoke passed with no uncaught page exceptions or console errors (`docs/verification_logs/ui-smoke.log`).
- Refreshed screenshot: `docs/screenshots/08_student_result.png`.
- A separate live capture of Student Application Detail on 25 December 2026 returned two timeline entries, one `tier-one` card, one `tier-two` card and both tier tags; it is saved as `docs/screenshots/10_student_review_trail.png`.
- The report's CR-6A/CR-6B rows are shaded amber/blue, the review trail is Figure 13, and slide 14 uses the matching amber CR-6A card.
- The computed colour and DOM checks are recorded in `docs/verification_logs/midterm-highlight.log`. No backend change or database reset was required for this pass; the shipped seed remained in place.
