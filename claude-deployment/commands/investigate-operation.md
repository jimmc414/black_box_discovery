---
description: Deep investigation of a single operation using SAD loops
argument-hint: <operation-name>
allowed-tools: Bash, Read, Write, Glob, Grep, Task, AskUserQuestion
---

# Investigate Operation

You are conducting a deep investigation of a specific operation using the SAD (Snapshot-Action-Diff) methodology.

## Your Task

Investigate the operation: `$ARGUMENTS`

### 1. Preparation

- Ensure sandbox is in a known state: `blackbox reset`
- Review any existing documentation for this operation
- Identify how to trigger the operation (UI path, API call, etc.)

### 2. Spawn Behavioral Mapper

```
Task: blackbox-behavioral-mapper

Investigate the operation: "$ARGUMENTS"

Execute the SAD Loop methodology:

PHASE 1: BASELINE
1. Reset sandbox: `blackbox reset`
2. Capture snapshot: `blackbox snapshot capture --name before_$ARGUMENTS`
3. Execute operation with standard inputs
4. Capture snapshot: `blackbox snapshot capture --name after_$ARGUMENTS`
5. Compute diff: `blackbox snapshot diff before_$ARGUMENTS after_$ARGUMENTS`
6. Document EVERY table and column affected

PHASE 2: INPUT VARIATION
For each input field:
- Test minimum valid value
- Test maximum valid value
- Test boundary values (0, negative, empty)
- Note which variations change behavior

PHASE 3: STATE VARIATION
Same inputs, different preconditions:
- Different entity states
- Different configuration settings
- Different dates/periods

PHASE 4: ERROR CONDITIONS
- Test invalid inputs
- Test constraint violations
- Document exact error messages

PHASE 5: TRANSACTION BOUNDARIES
- Identify what's atomic
- Test partial failure scenarios

DELIVERABLES:
1. operations/$ARGUMENTS/specification.yaml
   - Inputs (fields, types, constraints)
   - Outputs (affected tables, side effects)
   - Preconditions
   - Postconditions

2. operations/$ARGUMENTS/experiments.yaml
   - Log of all SAD loops run
   - Input variations tested
   - Observations

3. Flag for follow-up:
   - Computed values → queue for /extract-formula
   - State transitions → queue for /map-state-machine
   - Unexpected side effects → add to unknowns
```

### 3. Review Findings

After the agent completes:
- Read the specification file
- Check for computed values that need formula extraction
- Check for state transitions that need state machine mapping
- Review any unexpected side effects

### 4. Update Coverage

Add the operation to `coverage.json` in `operations_mapped` list.

### 5. Queue Follow-ups

If the investigation revealed:
- **Calculations**: Note for `/extract-formula`
- **State changes**: Note for `/map-state-machine`
- **Unexpected behavior**: Add to `unknowns/active.md`

## SAD Loop Pattern

```
┌─────────────┐    ┌─────────────┐    ┌─────────────┐
│  SNAPSHOT   │───▶│   ACTION    │───▶│  SNAPSHOT   │
│   (Before)  │    │  (Execute)  │    │   (After)   │
└─────────────┘    └─────────────┘    └─────────────┘
       │                                     │
       └──────────────┬──────────────────────┘
                      ▼
               ┌─────────────┐
               │    DIFF     │
               │  (Compare)  │
               └─────────────┘
```

## Key Principles

- **Capture everything** — The diff reveals hidden side effects
- **Vary systematically** — One variable at a time
- **Document precisely** — Future validation depends on this
- **Trust the data** — If the diff shows it, it happens
