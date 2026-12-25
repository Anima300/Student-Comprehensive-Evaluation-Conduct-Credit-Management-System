# Mid-Term Change Requests — Topic 6

The supplied `Mid-Term Change(2).docx` lists change requests for six project topics. This project is **topic 6: Student Comprehensive Evaluation & Conduct Credit Management System**, with changes **CR-6A** and **CR-6B**.

## CR-6A — Category Point Cap

**Requirement:** administrators can configure a maximum score cap per bonus category; automated scoring must enforce the cap and personal breakdowns must show both the raw sum and the effective (capped) score.

**Implementation**

- `evaluation_category.max_score` is part of the category model and is editable on the **Evaluation Categories** page (administrator only). The seed configuration has caps of 20, 30 and 10 for the three BONUS categories.
- `ResultService` computes `capped = min(raw sum, max_score)` for BASE and BONUS categories, then `contribution = capped × weight`. DEDUCTION categories are summed directly and have no cap.
- `CategoryBreakdownVO` stores `raw`, `cap`, `capped`, `weight` and `contribution`, so the value is available to every consumer.
- **My Result** now displays the raw values (`Base (raw)`, `Approved bonus (raw)`, `Deduction`) together with `Cap`, `Capped`, `Weight` and `Contribution`. The formula note explains `Capped = min(raw sum, cap)`.
- Colour highlighting: the student page has an amber **CR-6A** banner, blue `Cap` values and amber `Capped` values. A row is shaded light amber and gets a `cap` tag when `raw > cap` (a binding cap). The cap highlighting is visible in the seeded normal breakdown and is verified by the cap-binding recalculation below.

**Verification**

- `tools/verify_midterm.mjs`: every BASE/BONUS row in the stored breakdown has `capped = min(raw, cap)`; all three BONUS categories have a configurable numeric cap.
- Binding-cap test: the administrator changed the **Competition Awards** cap from 30 to 5, reopened the calculated term at `REVIEW_L2`, and recalculated. Student 2's breakdown then showed `raw = 10.00`, `cap = 5.00`, `capped = 5.00`, `contribution = 5.00`. The database was reset to the shipped seed afterward. See `docs/verification_logs/midterm-cap-binding.log`.
- Updated screenshot: [08_student_result.png](screenshots/08_student_result.png) shows the raw/capped columns and the amber CR-6A highlight.

## CR-6B — Review Audit Trail

**Requirement:** record both Class Representative and Advisor review timestamps, decisions and comments as an immutable timeline on each application, visible to the student; returned-and-resubmitted history must remain traceable.

**Implementation**

- `application_review_log` is append-only. Every review decision inserts one row with `tier`, `action`, `points_after`, `comment`, `reviewer_id` and `created_at`; no update or delete path exists for this table.
- The service attaches every log row to the application and resolves the reviewer's real name.
- The student's **Application Detail** page renders the full review trail as an `el-timeline`, with tier, action, points, reviewer, comment and timestamp. Logs are ordered oldest to newest. The same immutable rows are used by the advisor's tier-2 drawer.
- Colour highlighting: the trail panel has a blue **CR-6B** banner. Tier 1 cards are light blue with a blue left border; Tier 2 cards are light green with a green left border. Matching tier tags label each decision (`Tier 1 · Class Rep`, `Tier 2 · Advisor`).

**Verification**

- Application 1 (student 1) is seeded with two decisions:
  - Tier 1: `APPROVE`, 2.00 points, "Certificate and 4 service hours verified.", Wang Yu, 2026-05-15 10:00.
  - Tier 2: `APPROVE`, 2.00 points, "Confirmed.", Dr. Chen, 2026-06-02 14:30.
- `GET /api/applications/1` as `student1` returns both rows in chronological order; `tools/verify_midterm.mjs` checks the tier, reviewer, action, comment and timestamp fields.
- Resubmission is a new action on the same row while review history remains append-only; the main API suite (81 checks) covers the returned/resubmitted flow and the concurrency checks.

## No new schema migration

`evaluation_category.max_score` and `application_review_log` were already part of the initial schema and seed. CR-6A is therefore an enforcement/display completion and CR-6B is an existing append-only design that was verified and documented; no schema change was required.

## Evidence

- `docs/verification_logs/midterm-change.log` — 10/10 CR-6A/CR-6B checks passed.
- `docs/verification_logs/midterm-cap-binding.log` — cap lowered to 5, recalculation showed raw 10.00 / capped 5.00.
- `docs/verification_logs/smoke-review.log` — 81/81 main API checks passed after the change.
- `docs/verification_logs/ui-smoke.log` — nine pages, no uncaught exceptions or console errors.
- `docs/screenshots/08_student_result.png` — raw, cap and capped values in the student breakdown, with the amber CR-6A highlight.
- `docs/screenshots/10_student_review_trail.png` — colour-coded student review trail with both tiers and comments (CR-6B).
