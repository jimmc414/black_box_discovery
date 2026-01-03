---
description: Systematic search for unknown unknowns in the system
allowed-tools: Bash, Read, Write, Glob, Grep, Task
---

# Hunt Unknowns

You are conducting a systematic search for unknown unknowns — behavior we don't know we don't know about.

## Your Task

### 1. Spawn Unknown Hunter

```
Task: blackbox-unknown-hunter

Systematically search for unknown behavior using these techniques:

TECHNIQUE 1: GHOST TABLE DETECTION
1. Get list of tables touched by documented operations (from experiments/)
2. Query production for tables ranked by write frequency
3. Find: high writes + no documented operation = background process
4. Add findings to unknowns/ghost-tables.md

TECHNIQUE 2: THE "DO NOTHING" TEST
1. Reset sandbox: `blackbox reset`
2. Capture snapshot: `blackbox snapshot capture --name before_idle`
3. Wait (or advance system clock if possible to month-end, year-end)
4. Capture snapshot: `blackbox snapshot capture --name after_idle`
5. Diff: `blackbox snapshot diff before_idle after_idle`
6. Any changes = autonomous behavior (cron jobs, scheduled tasks)
7. Document in unknowns/autonomous-behavior.md

TECHNIQUE 3: CONFIGURATION PERMUTATION
For each configuration setting in the system:
1. Note current value
2. Change to different valid value
3. Run standard operation
4. Note behavioral differences
5. Reset configuration
Document config-dependent logic in unknowns/config-dependent.md

TECHNIQUE 4: ROLE PERMUTATION
For each user role:
1. Access system as that role
2. Document accessible features
3. Diff against base role
4. Permission-gated logic = business rules
Document in unknowns/role-specific.md

TECHNIQUE 5: REPORT ANALYSIS
For each report in the system:
1. Run the report
2. Analyze what data/calculations it shows
3. These reveal business rules not visible in transactions
Document hidden calculations in unknowns/report-derived-rules.md

TECHNIQUE 6: DATA ANOMALIES
Query for unusual patterns:
- Records violating expected constraints
- Extreme values
- Unusual timestamps (midnight, year boundaries)
- Records with unexpected NULL patterns
Each anomaly is a clue to investigate.

DELIVERABLES:
1. unknowns/active.md — Prioritized list of unknowns
2. unknowns/investigations/ — One file per deep investigation
3. Updates to coverage.json
```

### 2. Review Findings

After the agent completes, review:
- `unknowns/active.md` — Prioritized unknown list
- Ghost tables that need investigation
- Autonomous behavior that needs mapping
- Config-dependent paths that need testing

### 3. Prioritize

Rank unknowns by:
1. **Impact**: Does this affect core functionality?
2. **Risk**: Could this cause late-stage blockers?
3. **Frequency**: How often does this behavior occur?
4. **Dependencies**: Does understanding this unlock other work?

### 4. Queue Investigations

For each high-priority unknown:
- Create entry in `unknowns/investigations/<id>.md`
- Form hypotheses
- Design experiments to test hypotheses
- Link to relevant artifacts

## Key Unknown Categories

| Category | Detection Method | Typical Examples |
|----------|-----------------|------------------|
| Ghost Tables | Write frequency analysis | Audit logs, queues, caches |
| Scheduled Jobs | Do Nothing test | Accruals, period close, cleanup |
| Config Logic | Permutation testing | Feature flags, calculation modes |
| Role Logic | Role permutation | Approval workflows, access control |
| Hidden Formulas | Report analysis | Aggregations, derived fields |

## Key Principle

> The most dangerous bugs come from behavior we don't know exists. Proactive unknown hunting prevents late-stage surprises.

## Next Steps

After unknown hunting:
- Investigate high-priority unknowns
- Map any discovered operations
- Update validation test coverage
