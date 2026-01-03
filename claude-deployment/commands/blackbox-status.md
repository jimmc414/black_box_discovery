---
description: Show Black Box exploration progress and status dashboard
allowed-tools: Bash, Read, Glob, Grep
---

# Black Box Exploration Status

You are checking the status of a black box exploration project.

## Your Task

1. **Find the exploration directory**:
   - Look for `blackbox-exploration/` in the current directory or parent directories
   - If not found, inform the user they need to run `/blackbox-init` first

2. **Load and display status**:

```bash
blackbox status
```

3. **Analyze coverage** by reading artifacts:
   - Count files in `schema/` — tables documented
   - Count files in `operations/` — operations mapped
   - Count files in `entities/` — state machines extracted
   - Check `unknowns/active.md` — open questions
   - Check `validation/results/` — validation status

4. **Calculate coverage metrics**:
   - Tables analyzed / Total tables
   - Operations mapped / Total operations (if known)
   - Unknowns resolved / Total unknowns

5. **Identify priorities**:
   - What areas have lowest coverage?
   - What unknowns are blocking progress?
   - What validation is failing?

6. **Recommend next actions**:
   - If schema incomplete → `/schema-extract`
   - If operations unmapped → `/discover-operations` then `/investigate-operation`
   - If unknowns exist → `/hunt-unknowns` or investigate specific unknowns
   - If ready for validation → `/validate`

## Output Format

Present a clear dashboard:

```
## Exploration Status: <Target Name>

### Coverage
- Tables: X/Y analyzed (Z%)
- Operations: A/B mapped (C%)
- State Machines: D extracted
- Unknowns: E active, F resolved

### Recent Activity
- Last experiment: <date>
- Last snapshot: <id>

### Priorities
1. <highest priority action>
2. <second priority>
3. <third priority>

### Recommended Next Step
/command-to-run
```
