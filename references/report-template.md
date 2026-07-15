# Backend Debugging Report

## 1. Result

- **Status:** fixed | partially fixed | diagnosed only | not reproduced
- **Root cause:**
- **Impact:**
- **Affected scope:** request | user | tenant | service | environment | all traffic | data
- **Confidence:** high | medium | low

## 2. Failure statement

> Given [precondition], when [action], the backend [actual result] instead of [expected result].

## 3. Environment and baseline

- Repository/workspace:
- Branch/commit:
- Working tree state:
- Environment: local | test | CI | staging | production
- Runtime/framework:
- Package manager and lockfile:
- Database/ORM:
- Cache/queue/integrations:
- Start/test/build commands:
- Relevant configuration keys present (values redacted):

## 4. Minimal reproduction

### Preconditions

### Steps

### Expected

### Actual before fix

### Reproduction rate

## 5. Evidence timeline

| Time/order | Evidence | Label | Interpretation |
|---|---|---|---|
| 1 |  | FACT/HYPOTHESIS/UNKNOWN |  |

## 6. Findings — smallest to largest

| Order | Ladder level | Classification | Finding | Evidence | Impact | Resolution |
|---:|---:|---|---|---|---|---|
| 1 | 0-17 | root cause / contributing / symptom / unrelated |  |  |  |  |

## 7. Root-cause analysis

### Causal chain

1. Earliest condition:
2. Intermediate behavior:
3. Visible symptom:

### Why this is the root cause

### Why it was not caught earlier

## 8. Changes made

| File | Change | Reason | Risk |
|---|---|---|---|
|  |  |  |  |

## 9. Verification

| Check | Command/request | Result | Notes |
|---|---|---|---|
| Original reproduction |  | pass/fail |  |
| Regression test |  | pass/fail/not run |  |
| Negative case |  | pass/fail/not run |  |
| Boundary case |  | pass/fail/not run |  |
| Relevant tests |  | pass/fail/not run |  |
| Lint/type/build |  | pass/fail/not run |  |

## 10. Compatibility and security

- API contract impact:
- Data/schema impact:
- Authentication/authorization impact:
- Deployment-order requirements:
- Rollback considerations:

## 11. Remaining risks and unknowns

- 

## 12. Recommended follow-up

- [ ] Add/strengthen test
- [ ] Improve logs/metrics/traces
- [ ] Update runbook/docs
- [ ] Add configuration validation
- [ ] Add alert or dashboard
- [ ] Remove temporary instrumentation
