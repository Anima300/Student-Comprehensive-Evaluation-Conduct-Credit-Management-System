# API Reference

Base URL: `http://localhost:8080`

All JSON endpoints return the uniform envelope below. Successful calls use HTTP 200 and `code: 200`. Business errors use the matching HTTP status and the same `code`:

```json
{ "code": 200, "msg": "success", "data": { } }
```

| Status | Meaning |
|---|---|
| 400 | Validation/business rule failure (for example a missing comment, out-of-range points, duplicate application) |
| 401 | Missing/invalid JWT or disabled account |
| 403 | Authenticated but the role or data scope does not allow the action |
| 404 | Resource not found |
| 409 | Conflict: stale optimistic version, application already processed, closed/frozen term stage |
| 500 | Unexpected server error |

Authentication: send `Authorization: Bearer <token>` on every endpoint except `POST /api/auth/login` and `GET /uploads/**`. Roles are checked with `@RequireRole`; the role is always re-read from `sys_user` by `AuthInterceptor`.

Spring Boot Actuator also exposes `GET /actuator/health`, which returns the standard `{"status":"UP"}` payload rather than the `R<T>` envelope. The VS Code Spring Boot tooling uses it.

Pagination responses:

```json
{ "records": [], "total": 0, "page": 1, "size": 10 }
```

## 1. Authentication

### `POST /api/auth/login`

```json
{ "username": "admin", "password": "123456" }
```

Response:

```json
{
  "code": 200,
  "msg": "success",
  "data": {
    "token": "eyJhbGciOi...",
    "user": {
      "id": 1,
      "username": "admin",
      "realName": "Administrator",
      "role": "ADMIN",
      "studentNo": null,
      "classId": null,
      "className": null,
      "majorId": null,
      "majorName": null,
      "advisorClassIds": null,
      "advisorClassNames": null
    }
  }
}
```

### `GET /api/auth/me`

Returns the current user (same `user` shape as above). The role and enabled status are read live from `sys_user`.

## 2. Organization and accounts

All write endpoints in this section require `ADMIN`. Read endpoints are scoped by role.

### Majors

| Method | Path | Notes |
|---|---|---|
| GET | `/api/majors` | Any authenticated user |
| POST | `/api/majors` | `{name, code}`; both required and unique |
| PUT | `/api/majors/{id}` | Same body |
| DELETE | `/api/majors/{id}` | Fails while classes still reference the major |

### Classes

| Method | Path | Notes |
|---|---|---|
| GET | `/api/classes?majorId=` | Admin: all; advisor: advised classes; rep/student: own class |
| GET | `/api/classes/{id}/students` | Admin/advisor/rep; returns `{userId, studentNo, studentName, classId, className}` for the class; scope checked |
| POST | `/api/classes` | `{name, majorId, grade, repUserId?}`; assigning a rep removes that rep from any previous class |
| PUT | `/api/classes/{id}` | Same body; `repUserId` null clears the representative |
| DELETE | `/api/classes/{id}` | Fails while student profiles or calculated results reference the class |

### Accounts

All require `ADMIN`.

| Method | Path | Body / query |
|---|---|---|
| GET | `/api/users?keyword=&role=&status=&classId=&page=&size=` | Search by username/real name/student number; `classId` also matches advisors assigned to that class |
| GET | `/api/users/{id}` | |
| POST | `/api/users` | `{username, password?, realName, role, studentNo?, classId?, enrollmentYear?, advisorClassIds?, status?}` |
| PUT | `/api/users/{id}` | `{realName?, role?, status?, password?, studentNo?, classId?, enrollmentYear?, advisorClassIds?}` |
| DELETE | `/api/users/{id}` | Fails if the account already has evaluation records or reviewer history; disable it instead |

Role-specific assignment rules:

- `STUDENT`: `studentNo` and `classId` required; the major is derived from the class; a `student_profile` row is created.
- `REP`: `classId` required; `class_info.rep_user_id` is updated. A class has at most one representative.
- `ADVISOR`: `advisorClassIds` replaces the rows in `advisor_class`.
- `ADMIN`: no assignment.
- Password omitted on create → `123456`. Passwords are stored as BCrypt hashes.
- Changing a role is blocked when the account already has evaluation data. Disabling an account takes effect on the next request because the interceptor reads `sys_user.status`.

## 3. Terms, categories, rules

### Terms

| Method | Path | Role | Notes |
|---|---|---|---|
| GET | `/api/terms` | any | Includes `resultCount` and (for admins) `allowedNextStatuses` |
| GET | `/api/terms/{id}` | any | |
| POST | `/api/terms` | ADMIN | `{name, startDate?, endDate?}`; new terms start `OPEN` |
| PUT | `/api/terms/{id}` | ADMIN | name and dates only; status is changed through the endpoint below |
| DELETE | `/api/terms/{id}` | ADMIN | Fails if applications, base scores, deductions or results exist |
| POST | `/api/terms/{id}/status` | ADMIN | `{status}`; transition must exist in `term_status_transition`; `CALCULATED` is rejected here — use the result calculation endpoint |

Seeded manual transitions: `OPEN→REVIEW_L1`, `REVIEW_L1→OPEN`, `REVIEW_L1→REVIEW_L2`, `REVIEW_L2→REVIEW_L1`, `CALCULATED→PUBLISHED`, `CALCULATED→REVIEW_L2`, `CALCULATED→REVIEW_L1`, `CALCULATED→ARCHIVED`, `PUBLISHED→REVIEW_L2`, `PUBLISHED→REVIEW_L1`, `PUBLISHED→ARCHIVED`. `REVIEW_L2→CALCULATED` exists in the migration but is used only by `POST /api/results/calculate`. Every accepted change and every rejected manual transition is audited.

Term stage rules for submissions/reviews:

- submission: term must be `OPEN`
- tier 1 action: `OPEN` or `REVIEW_L1`
- tier 2 action: `REVIEW_L1` or `REVIEW_L2`
- calculation: `REVIEW_L2`
- `PUBLISHED`/`ARCHIVED`: submission, review, base/deduction/import changes and recalculation are rejected; blocked attempts are audited with `_BLOCKED` actions.

### Categories

| Method | Path | Role | Notes |
|---|---|---|---|
| GET | `/api/categories?type=BASE|BONUS|DEDUCTION` | any | Returns `weight`, `maxScore`, `type`, `sortOrder`, `status` |
| POST | `/api/categories` | ADMIN | `{name, code, type, weight, maxScore, sortOrder, status}` |
| PUT | `/api/categories/{id}` | ADMIN | Type change is rejected once the category has scoring data |
| DELETE | `/api/categories/{id}` | ADMIN | Fails while rules or scoring data reference it |

### Rules (award items)

| Method | Path | Role | Notes |
|---|---|---|---|
| GET | `/api/rules?categoryId=&type=&status=` | any | Rule VO includes `categoryName` and `categoryType` |
| GET | `/api/rules/{id}` | any | |
| POST | `/api/rules` | ADMIN | `{categoryId, name, points, minPoints?, maxPoints?, description?, status?}` |
| PUT | `/api/rules/{id}` | ADMIN | Same body; category change blocked after the rule has been used |
| DELETE | `/api/rules/{id}` | ADMIN | Fails while applications or deductions use the rule |

Rules can only belong to `BONUS` or `DEDUCTION` categories. `points` must be non-negative and within `minPoints`/`maxPoints` when those are present. Base categories are entered directly as base score records.

## 4. Student applications and files

### `POST /api/files/upload`

Role: any authenticated user. Multipart field `file`. Allowed extensions: `jpg, jpeg, png, gif, webp, pdf`; maximum 10 MB. Example:

```bash
curl -X POST http://localhost:8080/api/files/upload \
  -H "Authorization: Bearer $STUDENT_TOKEN" \
  -F "file=@evidence.pdf"
```

Response: `{url: "/uploads/<uuid>.pdf", name, size, type}`. Files are public at `/uploads/**`; their stored names are random and the URL is validated against the upload directory when a client submits it back.

### `GET /api/applications/my?termId=&status=&keyword=&page=&size=`

Role: `STUDENT`. Returns `PageResult<ApplicationVO>` for the logged-in student. `status` is one of the statuses below; `keyword` searches the rule, category and reason.

### `GET /api/applications/{id}`

Any role with access to the student. Returns one `ApplicationVO` including `reviewLogs` and `tier1Review` (the last tier-1 decision). A student sees only their own; a rep sees their own class; an advisor sees advised classes; admin sees all. Cross-class access returns 403.

### `POST /api/applications`

Role: `STUDENT`.

```json
{
  "termId": 2,
  "ruleId": 1,
  "reason": "Volunteered at the campus Welcome Day for 4 hours.",
  "attachmentUrl": "/uploads/xxxx.png",
  "attachmentName": "certificate.png",
  "attachmentSize": 12345,
  "attachmentType": "image/png"
}
```

- Term must be `OPEN`. If the term is `PUBLISHED`/`ARCHIVED` or another closed stage, the attempt is audited and rejected with 409.
- Rule/category must be active and of type `BONUS`.
- Duplicate `(student, term, rule)` is rejected with 400. If the existing row is `RETURNED_*`, the message tells the student to resubmit that row.
- New rows are `PENDING_L1`, `current_tier = 1`, `version = 1`, `applied_points = rule.points`.

### `POST /api/applications/{id}/resubmit`

Role: `STUDENT`, own application only. Body: `{reason, attachmentUrl?, attachmentName?, attachmentSize?, attachmentType?}`. Allowed only for `RETURNED_L1` / `RETURNED_L2` while the term is `OPEN`, `REVIEW_L1` or `REVIEW_L2`. The same row returns to `PENDING_L1`; `version` increments; `awarded_points` is cleared.

### Application statuses

`PENDING_L1`, `PENDING_L2`, `APPROVED`, `REJECTED_L1`, `REJECTED_L2`, `RETURNED_L1`, `RETURNED_L2`.

`ApplicationVO` fields: `id`, student name/number, class/major, term name/status, category, rule, `rulePoints`, `ruleMinPoints`, `ruleMaxPoints`, reason, attachment fields, `appliedPoints`, `awardedPoints`, status, `currentTier`, `version`, timestamps, `reviewLogs[]`, `tier1Review`.

## 5. Two-tier review (WP1)

All endpoints require `REP`, `ADVISOR` or `ADMIN`.

### `GET /api/reviews/queue?tier=1|2&status=&keyword=&termId=&page=&size=`

- `tier=1`: allowed for `REP` and `ADMIN`; `REP` sees only their own class.
- `tier=2`: allowed for `ADVISOR` and `ADMIN`; advisors see only advised classes.
- If `termId` is absent the newest term in `OPEN`/`REVIEW_L1`/`REVIEW_L2` is used (falling back to the newest term).
- If `status` is absent the pending status for the tier is used (`PENDING_L1` for tier 1, `PENDING_L2` for tier 2). An explicit status is allowed to inspect history within the same class scope.
- Each row includes the attachment fields and `tier1Review` (shown in the tier-2 drawer).
- `keyword` searches student name/number, rule name, category and reason.

### `GET /api/reviews/stats?termId=`

Returns:

```json
{ "termId": 2, "tier1Pending": 4, "tier2Pending": 2, "returned": 1, "approved": 3 }
```

Counts are scoped to the caller's visible classes.

### `POST /api/reviews/{id}/approve`

Body (optional): `{ "points": 2.5, "comment": "..." }`

- The current pending status determines the tier: `PENDING_L1` advances to `PENDING_L2` (`current_tier = 2`, recommended points stored in `awarded_points`); `PENDING_L2` advances to `APPROVED` (`current_tier = 3`, `awarded_points` frozen).
- If `points` is omitted: the tier-1 recommendation, then the requested points, then the rule default is used.
- Points must be non-negative and within the rule's `min_points`/`max_points` when present.
- A `REP` cannot act on a tier-2 row; an `ADVISOR` cannot act on a tier-1 row. Admin can act at either tier. The student must be in scope.
- A row that is no longer pending returns 409 `This application was already processed by someone else`; a stale `version` returns the same 409. The update is guarded by `id`, `version` and `status`.

### `POST /api/reviews/{id}/reject`

Body `{comment}`. The comment is mandatory. `PENDING_Lx` → `REJECTED_Lx`; the row becomes final. Points are not changed.

### `POST /api/reviews/{id}/return`

Body `{comment}`. The comment is mandatory. `PENDING_Lx` → `RETURNED_Lx`; a tier-2 advisor may return an application that tier 1 already approved. `awarded_points` is cleared so the resubmission can be reviewed again.

### `POST /api/reviews/batch-approve`

Body `{ids: [5, 6], points?: 2, comment?: "..."}`

- All-or-nothing in one transaction. If any id is out of scope, is not pending, has a stale version, or fails point validation, the whole batch rolls back.
- The error message starts with `Batch approve failed at application <id>:` and the response `data` contains `{failedId: <id>}`.
- If `points` is absent, each row uses its own tier-1 recommendation/default. The same tier/role rules apply to each row.

Every decision inserts one `application_review_log` row (`tier`, `action`, `points_after`, `comment`, `reviewer_id`) and one `audit_log` row. Comment is mandatory for reject/return; approve accepts an optional comment.

## 6. Base scores and deductions (WP2)

### `GET /api/base-scores?termId=&classId=`

Role: `ADVISOR` or `ADMIN`. Returns one row per student × active `BASE` category for the students in the class (or all visible students when `classId` is omitted):

```json
[
  {
    "id": 1,
    "studentId": 7,
    "studentNo": "20240101",
    "studentName": "Li Wei",
    "termId": 2,
    "classId": 1,
    "className": "Computer Science 2401",
    "categoryId": 1,
    "categoryName": "Academic Performance",
    "sortOrder": 1,
    "score": 92.00
  }
]
```

### `POST /api/base-scores`

Role: `ADVISOR` or `ADMIN`, student within scope. Body `{studentId, termId, categoryId, score}`. Category must be an active `BASE` category; score must be in `[0, max_score]`. Upserts on `(student_id, term_id, category_id)`. Blocked for `PUBLISHED`/`ARCHIVED` terms (409 + audit).

### `GET /api/base-scores/template?termId=&classId=`

Role: `ADVISOR` or `ADMIN`. Downloads `base_scores_template_<termName>.xlsx`. The sheet has `Student No.`, `Name`, then one column per active `BASE` category. Rows for the students in the selected class (or all visible students) are pre-filled with numbers/names and blank score cells.

### `POST /api/base-scores/import?termId=` (multipart, field `file`)

Role: `ADVISOR` or `ADMIN`. `.xlsx` generated from the template. Behaviour:

- The first row must exactly match the template header; otherwise the whole file is rejected with 400 `The file header does not match the template`.
- Rows with no score values are skipped.
- Unknown student numbers and students outside the caller's classes are row errors.
- A non-numeric or out-of-range score returns a row error such as `score out of range 0-100`.
- Valid rows are upserted; valid scores in a row are saved together only if every score in that row is valid.
- Response:

```json
{
  "success": 2,
  "failed": [
    { "row": 5, "studentNo": "20240104", "message": "score out of range 0-100" },
    { "row": 6, "studentNo": "99999999", "message": "unknown student number" }
  ]
}
```

`row` is the 1-based Excel row number, including the header as row 1. The import is blocked for `PUBLISHED`/`ARCHIVED` terms.

### Deductions

| Method | Path | Role | Notes |
|---|---|---|---|
| GET | `/api/deductions?termId=&classId=&studentId=` | ADVISOR/ADMIN | Scope filtered; includes evidence, rule, category, recorder and student names |
| POST | `/api/deductions` | ADVISOR/ADMIN | `{studentId, termId, categoryId, ruleId, points?, reason, evidenceUrl?, evidenceName?}` |
| DELETE | `/api/deductions/{id}` | ADVISOR/ADMIN | Scope checked; blocked for PUBLISHED/ARCHIVED |

Category must be type `DEDUCTION` and active; the rule must belong to that category and be active. `points` defaults to `rule.points` and must be within the rule range. `reason` is mandatory. Evidence is optional and can be uploaded through `/api/files/upload`.

## 7. Scoring, ranking and breakdown (WP3)

### `POST /api/results/calculate?termId=`

Role: `ADMIN`. The term must be `REVIEW_L2` and the transition `REVIEW_L2 → CALCULATED` must exist in `term_status_transition`. It:

1. Reads active categories and their `weight` / `max_score` from the database.
2. For every student with a `student_profile`, groups base records, approved bonus applications and deductions for the term.
3. Stores `base_total`, `bonus_total`, `deduction_total`, `final_score`, `base_json`, `bonus_json`, `deduction_json` in `student_term_result` (upsert on student + term).
4. Computes `class_rank` and `major_rank` with `RANK()` and the tie-break `final_score DESC, base_total DESC, student_id ASC`.
5. Moves the term to `CALCULATED` and writes audit rows.

Calculation is rejected with 409 for `PUBLISHED`/`ARCHIVED` or any status other than `REVIEW_L2`; the attempted calculation is audited. To recalculate after publishing, first move the term back to `REVIEW_L2`.

### `GET /api/results/ranking?termId=&classId=` or `?termId=&majorId=`

- A **student** or **rep** may view only their own class ranking; passing a major id is 403.
- An **advisor** may view class rankings for advised classes and major rankings restricted to advised-class rows.
- **Admin** may view any class or major.
- If neither parameter is supplied, a student/rep defaults to their own class.
- Rows are ordered by the stored class rank (or major rank) and contain `rank`, student number/name, class, base/bonus/deduction/final totals.

### `GET /api/results/me?termId=`

Role: `STUDENT`. If `termId` is omitted, the latest term with a stored result for that student is used. Returns:

```json
{
  "studentId": 7,
  "studentNo": "20240101",
  "studentName": "Li Wei",
  "classId": 1,
  "className": "Computer Science 2401",
  "majorId": 1,
  "majorName": "Computer Science",
  "termId": 2,
  "termName": "2026-2027-1",
  "baseTotal": 89.20,
  "bonusTotal": 2.00,
  "deductionTotal": 0.00,
  "finalScore": 91.20,
  "classRank": 2,
  "majorRank": 2,
  "calculatedAt": "2026-12-18T13:18:00",
  "breakdown": [
    {
      "categoryId": 1,
      "categoryName": "Academic Performance",
      "type": "BASE",
      "raw": 92.00,
      "base": 92.00,
      "bonus": 0.00,
      "deduction": 0.00,
      "cap": 100.00,
      "capped": 92.00,
      "weight": 0.6000,
      "contribution": 55.20
    }
  ]
}
```

For BASE/BONUS categories `cap`, `capped` and `weight` are present and `contribution = capped × weight`. DEDUCTION rows have `deduction = raw`, `contribution = -raw`, and null `cap`/`capped`/`weight` because deductions are summed directly.

### `GET /api/results/{studentId}?termId=`

Same `ResultVO` for any role with scope access to the student (own, own class, advised class, or admin). Otherwise 403.

### Scoring formula

```text
category_capped = min(sum(base or approved bonus points in category), category.max_score)
base_total      = Σ (category_capped × category.weight) over BASE categories
bonus_total     = Σ (category_capped × category.weight) over BONUS categories
deduction_total = Σ confirmed deductions in DEDUCTION categories
final_score     = max(0, base_total + bonus_total − deduction_total)
```

Contributions and totals are stored as 2-decimal `HALF_UP` values; the totals are the sum of the rounded contributions so the JSON breakdown, screen and workbook agree.

## 8. Excel export (WP4)

### `GET /api/export/ranking?termId=&classId=`

Role: `ADMIN`, `ADVISOR` or `REP`; class scope is enforced (an advisor can only export advised classes; a rep only their class). Returns an `.xlsx` file with `Content-Disposition` and the stable filename `ranking_<class>_<term>.xlsx` (spaces/punctuation replaced by `_`). The workbook contains:

- merged title `Comprehensive Evaluation Ranking`,
- merged term and class rows,
- header `Rank, Student No., Name, Base Total, Bonus Total, Deduction, Final Score`,
- numeric score cells with `0.00` formatting, text student numbers,
- thin borders, column widths, frozen header and auto-filter,
- a tie-break note.

Rows and numbers are produced by the same `ResultService.ranking` used by the screen.

### `GET /api/export/student/{studentId}?termId=`

Any role with scope. Returns `report_<studentNo>_<term>.xlsx` containing a merged title, a student/term/class/major header block, one row per category (`Base`, `Bonus`, `Deduction`, `Cap`, `Weight`, `Contribution`), and a total row. The final-score header cell and the total row are numeric. No result → 404.

## 9. Dashboard statistics (WP5)

### `GET /api/stats/overview?termId=`

Role: `ADMIN`, `ADVISOR` or `REP`. Scope-filtered statistics for the selected term:

```json
{
  "termId": 2,
  "termName": "2026-2027-1",
  "termStatus": "REVIEW_L2",
  "totalStudents": 8,
  "resultCount": 8,
  "averageScore": 87.16,
  "applicationStatusCounts": {
    "PENDING_L1": 4, "PENDING_L2": 2, "APPROVED": 3,
    "REJECTED_L1": 0, "REJECTED_L2": 0, "RETURNED_L1": 1, "RETURNED_L2": 0
  },
  "scoreBucketLabels": ["0-59", "60-69", "70-79", "80-89", "90+"],
  "statusFunnel": [
    { "status": "PENDING_L1", "count": 4 },
    { "status": "PENDING_L2", "count": 2 },
    { "status": "APPROVED", "count": 3 }
  ],
  "bonusByCategory": [
    { "categoryId": 4, "categoryName": "Volunteer Service", "points": 2.00 }
  ],
  "scoreDistribution": [
    {
      "classId": 1,
      "className": "Computer Science 2401",
      "buckets": [0, 0, 0, 1, 3],
      "studentCount": 4,
      "averageScore": 89.70
    }
  ]
}
```

`totalStudents` is the number of students in scope; `resultCount` is the number of calculated result rows in the term; `averageScore` is the average of `final_score` over those rows. If no results exist the average is `0.00` and the student counts are zero. The frontend Dashboard renders a stacked bar (score distribution per class), a donut (approved bonus by category) and a funnel (status counts).

## 10. Audit logs

### `GET /api/audit-logs?page=&size=&module=&action=`

Role: `ADMIN`. Returns `PageResult<AuditLog>` newest first. `action` can include the `_BLOCKED` suffix written by rejected attempts:

- `SUBMIT_BLOCKED`, `RESUBMIT_BLOCKED` — application on a closed/frozen term
- `APPROVE_BLOCKED`, `REJECT_BLOCKED`, `RETURN_BLOCKED` — review action at the wrong term stage or on a frozen term
- `CALCULATE_BLOCKED` — recalculation on a published/archived term
- `UPSERT_BLOCKED`, `IMPORT_BLOCKED`, `CREATE_BLOCKED`, `DELETE_BLOCKED` — base-score/deduction changes on a frozen term

Audit rows include `before_json` and `after_json` where applicable.

## Representative curl commands

```bash
# Sign in and capture a token
TOKEN=$(curl -s -X POST http://localhost:8080/api/auth/login \
  -H 'Content-Type: application/json' \
  -d '{"username":"rep1","password":"123456"}' | jq -r '.data.token')

# Scoped tier-1 queue
curl -s "http://localhost:8080/api/reviews/queue?tier=1&page=1&size=10" \
  -H "Authorization: Bearer $TOKEN"

# Approve a tier-1 application with points and a comment
curl -s -X POST http://localhost:8080/api/reviews/5/approve \
  -H "Authorization: Bearer $TOKEN" \
  -H 'Content-Type: application/json' \
  -d '{"points":2,"comment":"Tier-1 verified"}'

# Reject without a comment -> 400
curl -s -o /dev/null -w '%{http_code}\n' -X POST http://localhost:8080/api/reviews/5/reject \
  -H "Authorization: Bearer $TOKEN" \
  -H 'Content-Type: application/json' \
  -d '{"comment":""}'

# Admin term transition, calculation and export
ADMIN=$(curl -s -X POST http://localhost:8080/api/auth/login \
  -H 'Content-Type: application/json' \
  -d '{"username":"admin","password":"123456"}' | jq -r '.data.token')
curl -s -X POST http://localhost:8080/api/terms/2/status \
  -H "Authorization: Bearer $ADMIN" -H 'Content-Type: application/json' \
  -d '{"status":"REVIEW_L2"}'
curl -s -X POST "http://localhost:8080/api/results/calculate?termId=2" \
  -H "Authorization: Bearer $ADMIN"
curl -s -o ranking.xlsx "http://localhost:8080/api/export/ranking?termId=2&classId=1" \
  -H "Authorization: Bearer $ADMIN"
```
