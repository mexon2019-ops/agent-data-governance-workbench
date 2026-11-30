# A-001 PR #45 — code review round 2 (Sprints 273–288)

Review ref: `e1d737fa2388694306dd91efeecc2c8c51f10593`  
Scope: governance findings registry, rule catalog, scan executor, scan runs and task linkage. This is a static review of the PR patch; CI green is not proof these cases are covered.

## Findings

### CR-02-01 — Scan executor continues after exceptions without savepoint/rollback (High)
- Location: `backend/app/main.py`, `run_governance_scan`, per-rule `try/except`.
- Risk: catching an exception after SQLAlchemy has encountered a DB-level failure can leave the Session/transaction unusable; subsequent rule execution and final commit may fail or rollback unrelated scan work. The scan reports partial failure but does not isolate each rule's transaction boundary.
- Recommendation: isolate rule execution with savepoints (nested transactions), rollback the savepoint on failure, and ensure scan-run status/message is committed independently; test failure on one rule followed by successful later rule.

### CR-02-02 — Rule “version” is only an incrementing current-row counter, not historical versioning (High)
- Location: `upsert_governance_rule`.
- Risk: overwrites configuration in the same catalog row while incrementing `version`; historical rule configurations are not retained, and scan-run records do not store rule-version snapshots. A past scan therefore cannot be reproduced or audited against the exact configuration used.
- Recommendation: create immutable rule-version records or persist per-run rule code/version/config snapshots. Test that modifying a rule preserves the prior version and that scan history identifies the version executed.

### CR-02-03 — Status transition note is accepted but not persisted (Medium)
- Location: `update_finding_status`.
- Risk: endpoint accepts `note` but only changes status and writes generic audit metadata; the note is returned nowhere and stored nowhere. Review rationale is lost.
- Recommendation: persist a dedicated status-event history record with actor, prior/new status, note and timestamp; ensure audit payload is safe and bounded.

### CR-02-04 — Finding/task linkage is not race-safe (Medium)
- Location: `finding_create_task`.
- Risk: application-level `if row.task_id` check alone allows concurrent requests to pass before either commits, potentially creating multiple tasks and linking only one. No DB constraint/locking prevents duplicate tasks.
- Recommendation: enforce a unique source-key constraint for finding-originated tasks (or lock the finding row and transactionally enforce linkage); add concurrent duplicate-request test.

### CR-02-05 — Finding registration may produce uncaught uniqueness conflict under concurrent duplicate submissions (Medium)
- Location: `register_governance_finding`.
- Risk: fingerprint lookup followed by insert is not atomic; simultaneous registrations can collide on unique fingerprint and return server error rather than idempotent result.
- Recommendation: use database-native upsert or handle IntegrityError with rollback/re-fetch; test concurrent identical requests.

## Positive observations
- Scan templates are allowlisted; arbitrary SQL is not accepted.
- Scan executor operates on stored metadata/governance records and avoids source-row mutation.
- Scope and rule-ID inputs have explicit bounds/validation; findings list pagination is capped.
- Scan run records capture counts and a summary of errors, although rule-version snapshots and transaction isolation need improvement.
- Finding-to-task duplicate prevention exists for sequential requests but needs concurrency protection.

## Review disposition
- CI Run #272 verifies the configured tests/build/browser smoke scope.
- These review findings remain unverified/unfixed and should block acceptance of this PR until addressed or explicitly risk-accepted.
- PR remains Draft and unmerged.
