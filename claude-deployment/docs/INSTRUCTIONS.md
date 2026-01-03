# Black Box Discovery Framework - Universal Instructions

## Purpose

This document provides universal instructions for reverse-engineering **any** black box system. These instructions are target-agnostic and can be customized for specific implementations.

---

## Core Principles

### The Fundamental Constraint

```
There is no alternative system, no vendor path, no fallback.
Iteration is unlimited—100 failed attempts are acceptable if attempt 101 succeeds.
Focus entirely on systematic reverse-engineering that maximizes eventual success probability,
not speed to first attempt.
```

### The Methodology

Treat the target system as a **physical phenomenon to be modeled**, not software to be understood:

1. **The system is a black box** — You cannot see inside
2. **The data is the truth** — Database state is objective reality
3. **Behavior is discoverable** — Through controlled experimentation
4. **Success is binary** — 95% equivalent is failure

---

## Universal Discovery Process

### Phase 1: Infrastructure Setup

Before any exploration, establish:

1. **Observation Capability**
   - Snapshot capture mechanism
   - Diff computation tool
   - Experiment logging system

2. **Controlled Environment**
   - Sandbox/test environment access
   - Reset capability to known states
   - Isolation from production

3. **Artifact Storage**
   - Structured directory for findings
   - Version-controlled documentation
   - Searchable experiment logs

### Phase 2: Static Discovery

Extract everything observable without triggering behavior:

1. **Schema Extraction**
   - All tables, columns, types, constraints
   - Foreign key relationships (explicit)
   - Indexes (reveal query patterns)
   - **Triggers** (hidden business logic — critical!)

2. **Relationship Mapping**
   - Explicit: Foreign key constraints
   - Implicit: Naming conventions (`customer_id` → `customers`)
   - Inferred: Data correlation analysis

3. **Data Archaeology**
   - Enum values (distinct column values)
   - Null patterns (conditional requirements)
   - Temporal patterns (when data changes)
   - Immutability (columns that never change)

### Phase 3: Operation Discovery

Identify everything the system can do:

1. **Surface Enumeration**
   - UI screens, forms, buttons
   - API endpoints
   - Menu items and navigation
   - Configuration options

2. **Role Permutation**
   - Run discovery under each user role
   - Diff accessible features
   - Permission-gated logic = business rules

3. **Pattern Analysis**
   - Audit log patterns
   - Table write frequencies
   - Common operation sequences

### Phase 4: Behavioral Mapping (SAD Loop)

For each operation, execute controlled experiments:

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

**For each operation:**
1. Reset to known state
2. Snapshot before
3. Execute with baseline inputs
4. Snapshot after
5. Compute and analyze diff
6. Document all affected tables/columns

**Systematic variation:**
- Vary one input at a time
- Test boundaries (min, max, zero, null)
- Test different preconditions
- Test error conditions

### Phase 5: Deep Analysis

For complex discoveries:

1. **Formula Extraction**
   - High-volume input variation
   - Symbolic regression
   - Rounding/precision analysis
   - Edge case validation

2. **State Machine Extraction**
   - Enumerate all states (from production data)
   - Build transition matrix (from history)
   - Identify forbidden transitions (never occur)
   - Document guard clauses (error messages)

3. **Dependency Mapping**
   - Data flow (which tables affect which)
   - Operation dependencies (A must happen before B)
   - Transaction boundaries (what's atomic)

### Phase 6: Unknown Discovery

Find what you don't know to look for:

1. **Ghost Table Detection**
   - Tables with writes but no UI presence
   - = Background processes to investigate

2. **Do Nothing Test**
   - Snapshot, wait (24h+), snapshot, diff
   - Any changes = autonomous behavior

3. **Configuration Permutation**
   - Change each setting, observe behavior
   - Configuration is code

4. **Report Analysis**
   - Reports reveal hidden calculations
   - Trace displayed values to source

5. **Anomaly Mining**
   - Records violating expected patterns
   - Extreme values
   - Unusual timestamps

### Phase 7: Validation

Prove equivalence between original and replica:

1. **Golden Dataset Construction**
   - Production samples
   - Edge cases from exploration
   - Historical replay data

2. **Comparison Testing**
   - Same inputs → Same outputs
   - Ignore non-deterministic (IDs, timestamps)
   - Match all business data exactly

3. **Invariant Testing**
   - Rules that must always hold
   - Run continuously
   - Violations = missing logic

4. **Shadow Mode**
   - Run both systems in parallel
   - Compare outputs continuously
   - Alert on divergence

---

## Universal Techniques

### Technique 1: Subtraction Method

```
Total Territory (Schema) - Known Map (UI) = Hidden Delta (Unknown)
```

What exists but isn't accessible through the UI?

### Technique 2: Statistical Archaeology

Infer rules from data distributions:
- If column X is never NULL when Y = 'A', that's a validation rule
- If values cluster at specific ranges, that's a business constraint

### Technique 3: Forbidden Transition Detection

What NEVER happens is as informative as what does:
- States that never transition to certain states = guard clauses
- Columns that never exceed certain values = constraints

### Technique 4: Temporal Boundary Testing

Test at critical times:
- End of day, month, quarter, year
- Leap day, DST transitions
- Business-specific cutoffs

### Technique 5: Production Write Frequency Analysis

```sql
SELECT table_name, COUNT(*) writes
FROM audit_log
GROUP BY table_name
ORDER BY writes DESC
```

High writes + No UI = Background process

---

## Artifact Specification

### Directory Structure

```
blackbox-exploration/
├── .blackbox/
│   ├── config.yaml        # Target configuration
│   ├── profile.yaml       # Domain profile
│   └── coverage.json      # Exploration progress
│
├── schema/
│   ├── entities.md        # Table catalog
│   ├── relationships.md   # ER diagram
│   ├── triggers.md        # Trigger analysis (CRITICAL)
│   └── constraints.md     # Discovered constraints
│
├── operations/
│   └── {operation}/
│       ├── spec.yaml      # Behavioral specification
│       ├── experiments/   # SAD loop logs
│       └── formulas/      # Extracted calculations
│
├── entities/
│   └── {entity}/
│       ├── definition.yaml
│       └── state-machine.yaml
│
├── unknowns/
│   ├── active.md          # Open questions
│   └── investigations/    # Deep dives
│
└── validation/
    ├── golden-tests/      # Test cases
    └── results/           # Validation runs
```

### Operation Specification Format

```yaml
operation:
  name: "Operation Name"
  trigger: "How to invoke (UI path, API, etc.)"

inputs:
  - name: "field_name"
    type: "data_type"
    required: true|false
    constraints: "validation rules"

preconditions:
  - "Condition that must be true before"

effects:
  tables_modified:
    - table: "table_name"
      operation: INSERT|UPDATE|DELETE
      columns: [affected_columns]

  computed_values:
    - name: "value_name"
      formula: "calculation"

  side_effects:
    - "Unexpected changes"

postconditions:
  - "State after operation"

error_conditions:
  - condition: "When this happens"
    message: "Exact error text"
```

### Experiment Log Format

```yaml
experiment:
  id: "unique_id"
  operation: "operation_name"
  variant: "what makes this different"
  hypothesis: "what we expect"

  snapshots:
    before: "snapshot_id"
    after: "snapshot_id"

  inputs:
    field: value

  observations:
    tables_changed: [list]
    values_computed: {field: value}
    unexpected: [list]

  conclusions:
    - "what we learned"

  follow_ups:
    - "what to investigate next"
```

---

## Customization Points

### 1. Profile Selection

Choose or create a profile for your target domain:
- `generic.yaml` — Blank template
- `accounting.yaml` — Financial systems
- `case-management.yaml` — Case/ticket systems
- `ecommerce.yaml` — Online retail
- `crm.yaml` — Customer management

### 2. Vocabulary Mapping

Map framework terms to domain terms:
```yaml
vocabulary:
  entity: "your_term"      # What you call data objects
  operation: "your_term"   # What you call actions
  status: "your_term"      # What you call state
```

### 3. Invariant Definition

Define rules that must always hold:
```yaml
invariants:
  - name: "rule_name"
    rule: "description"
    tables: [affected_tables]
```

### 4. Operation Hints

Tell the framework what to look for:
```yaml
operations:
  categories:
    - name: "Category"
      patterns: ["verb1", "verb2"]
```

---

## Success Criteria

Exploration is complete when:

- [ ] All tables documented and classified
- [ ] All triggers analyzed and documented
- [ ] All operations cataloged and mapped
- [ ] All state machines extracted
- [ ] All calculations reverse-engineered
- [ ] No high-priority unknowns remain
- [ ] Golden test suite passes at 100%
- [ ] Shadow mode shows zero divergence

---

## Key Reminders

1. **Triggers contain hidden logic** — Always extract and analyze
2. **Reports reveal calculations** — Mine them for formulas
3. **Configuration is code** — Test all permutations
4. **Absence is signal** — What never happens defines rules
5. **The diff tells the truth** — Trust it over assumptions
6. **Document immediately** — Memory fades, artifacts persist
7. **Iterate relentlessly** — Each experiment teaches something
