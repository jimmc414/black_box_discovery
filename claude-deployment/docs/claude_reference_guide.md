# Black Box Discovery Framework - Claude Code Reference Guide

## Purpose

This document tells Claude Code exactly what this framework is for and how all components fit together. Read this when working on any black box exploration task.

---

## Framework Overview

The Black Box Discovery Framework is a systematic reverse-engineering toolkit for legacy systems. It treats target systems as **physical phenomena to be modeled** through controlled experimentation, not software to be understood through documentation.

### Core Principle

> The database state is the only objective truth. The UI is merely one of several input vectors.

### Strategic Constraints (Always Remember)

1. **No alternatives exist** — Do not suggest migrations, vendor solutions, or pivots
2. **Unlimited iteration** — 100 failed attempts followed by success is acceptable
3. **Binary success** — 95% functional is failure; the replacement must produce identical outputs for identical inputs

---

## Core Methodology: SAD Loop

Every behavioral discovery follows the **Snapshot-Action-Diff** pattern:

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
                      │
                      ▼
               ┌─────────────┐
               │  DOCUMENT   │
               │  (Record)   │
               └─────────────┘
```

### Why SAD Works

- **Captures hidden side effects** — Operations often modify unexpected tables
- **Eliminates documentation dependency** — Behavior is directly observed
- **Enables formula derivation** — Run thousands of variations to infer calculations
- **Supports validation** — Replay against replica for equivalence testing

---

## Component Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                     User Interaction Layer                       │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐           │
│  │ /blackbox-   │  │ /investigate │  │ /hunt-       │           │
│  │    init      │  │  -operation  │  │   unknowns   │  ...      │
│  └──────────────┘  └──────────────┘  └──────────────┘           │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                      Agent Layer                                 │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐           │
│  │ blackbox-    │  │ blackbox-    │  │ blackbox-    │           │
│  │ orchestrator │  │ schema-      │  │ behavioral-  │  ...      │
│  │              │  │   analyst    │  │    mapper    │           │
│  └──────────────┘  └──────────────┘  └──────────────┘           │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                    Python Tooling Layer                          │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐           │
│  │   Snapshot   │  │     Diff     │  │   Adapters   │           │
│  │   Manager    │  │    Engine    │  │ (SQLite,etc) │           │
│  └──────────────┘  └──────────────┘  └──────────────┘           │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                    Artifact Storage Layer                        │
│         blackbox-exploration/                                    │
│         ├── schema/          (extracted structure)               │
│         ├── operations/      (behavioral specs)                  │
│         ├── experiments/     (SAD loop logs)                     │
│         ├── unknowns/        (open questions)                    │
│         └── validation/      (golden tests)                      │
└─────────────────────────────────────────────────────────────────┘
```

---

## Commands Reference

### Initialization & Status

| Command | Purpose | When to Use |
|---------|---------|-------------|
| `/blackbox-init` | Initialize exploration infrastructure | Start of project |
| `/blackbox-status` | Show progress dashboard | Check coverage, plan next steps |
| `/blackbox-explore` | Master orchestration session | Main exploration workflow |

### Discovery

| Command | Purpose | When to Use |
|---------|---------|-------------|
| `/schema-extract` | Extract complete database schema | First discovery phase |
| `/data-archaeology` | Mine data patterns for rules | After schema extraction |
| `/discover-operations` | Build operation catalog | After understanding schema |

### Behavioral Mapping

| Command | Purpose | When to Use |
|---------|---------|-------------|
| `/investigate-operation <name>` | Deep SAD loop investigation | For each discovered operation |
| `/extract-formula <op> <calc>` | Reverse-engineer calculation | When computed values found |
| `/map-state-machine <entity>` | Extract state transitions | When status columns found |

### Unknown Discovery

| Command | Purpose | When to Use |
|---------|---------|-------------|
| `/hunt-unknowns` | Systematic unknown search | Periodically, after major phases |

### Validation

| Command | Purpose | When to Use |
|---------|---------|-------------|
| `/generate-golden-tests <scope>` | Create test cases | Before replica validation |
| `/validate <scope>` | Run equivalence tests | After implementing replica |

---

## Agents Reference

### `blackbox-orchestrator`

**Role**: Master coordinator that sequences exploration phases

**Capabilities**:
- Reviews current coverage state
- Identifies highest-priority gaps
- Delegates to specialist agents
- Integrates findings across sessions

**When Spawned**: By `/blackbox-explore`

### `blackbox-schema-analyst`

**Role**: Database structure expert

**Capabilities**:
- Extracts tables, columns, constraints
- Identifies triggers (hidden business logic!)
- Maps relationships (explicit and inferred)
- Classifies tables (reference, transactional, audit)

**When Spawned**: By `/schema-extract`

### `blackbox-behavioral-mapper`

**Role**: SAD loop execution specialist

**Capabilities**:
- Executes controlled experiments
- Varies inputs systematically
- Documents all side effects
- Generates behavioral specifications

**When Spawned**: By `/investigate-operation`

### `blackbox-data-archaeologist`

**Role**: Data pattern mining specialist

**Capabilities**:
- Enum discovery from distinct values
- Conditional nullability rules (decision tree)
- Immutability classification
- Temporal pattern detection

**When Spawned**: By `/data-archaeology`

### `blackbox-formula-extractor`

**Role**: Calculation reverse-engineering specialist

**Capabilities**:
- High-volume input variation
- Symbolic regression for formula derivation
- Rounding/precision analysis
- Formula validation

**When Spawned**: By `/extract-formula`

### `blackbox-state-analyst`

**Role**: State machine extraction specialist

**Capabilities**:
- State enumeration from production data
- Transition matrix construction
- Forbidden transition detection
- Guard clause documentation

**When Spawned**: By `/map-state-machine`

### `blackbox-unknown-hunter`

**Role**: Unknown unknown discovery specialist

**Capabilities**:
- Ghost table detection (written but not UI-visible)
- "Do Nothing" test (autonomous behavior)
- Configuration permutation
- Report analysis for hidden rules

**When Spawned**: By `/hunt-unknowns`

### `blackbox-validator`

**Role**: Equivalence validation specialist

**Capabilities**:
- Golden test execution
- Output comparison (with semantic awareness)
- Divergence documentation
- Coverage tracking

**When Spawned**: By `/validate`

---

## Python CLI Reference

After installing the package (`pip install -e .`), these commands are available:

```bash
# Initialize exploration
blackbox init <path> --name "System Name" --database sqlite

# Capture snapshots
blackbox snapshot capture --name baseline
blackbox snapshot capture --name after_create_invoice

# Compare snapshots
blackbox snapshot diff <before_id> <after_id>
blackbox snapshot diff <before_id> <after_id> --output markdown

# List snapshots
blackbox snapshot list

# Reset sandbox
blackbox reset
blackbox reset --snapshot-id <specific_snapshot>

# Show status
blackbox status

# Extract schema
blackbox schema
```

---

## Artifact Structure

When `/blackbox-init` runs, it creates:

```
blackbox-exploration/
├── .blackbox/
│   ├── config.yaml          # Target system configuration
│   ├── session.json         # Current session state
│   └── coverage.json        # Exploration coverage metrics
│
├── infrastructure/
│   ├── snapshots/           # Stored snapshots (JSON/pickle)
│   └── backups/             # Database backups
│
├── experiments/
│   ├── log.jsonl            # Append-only experiment log
│   ├── index.json           # Searchable experiment index
│   └── *.md                 # Individual experiment reports
│
├── schema/
│   ├── entities.md          # Entity catalog
│   ├── relationships.md     # ER diagram and FK documentation
│   ├── constraints.md       # Discovered constraints
│   └── triggers.md          # Trigger analysis (CRITICAL!)
│
├── entities/
│   └── <entity-name>.md     # Per-entity specification
│
├── operations/
│   ├── catalog.md           # Operation index
│   └── <operation-name>/
│       ├── specification.yaml
│       ├── experiments.yaml
│       └── formulas/
│
├── dependencies/
│   ├── operation-entity.md  # Which operations affect which entities
│   ├── entity-entity.md     # Entity relationships
│   └── graphs/              # Mermaid diagrams
│
├── unknowns/
│   ├── active.md            # Currently unknown unknowns
│   ├── resolved.md          # Resolved unknowns
│   └── investigations/      # Deep-dive investigation notes
│
├── validation/
│   ├── golden-tests/        # Generated test cases
│   ├── results/             # Validation run results
│   └── divergences/         # Documented divergences
│
└── reports/
    └── progress.md          # Auto-updated progress dashboard
```

---

## Key Techniques

### 1. Ghost Table Detection

Tables written to in production but not touched by UI = background processes.

```sql
-- Find tables by write frequency
SELECT table_name, COUNT(*) as writes
FROM audit_log
WHERE timestamp > NOW() - INTERVAL '7 days'
GROUP BY table_name
ORDER BY writes DESC
```

Compare against UI-touched tables (from experiment logs).

### 2. The "Do Nothing" Test

```
1. Capture snapshot
2. Wait 24 hours (or advance clock)
3. Capture snapshot
4. Diff

Any changes = autonomous behavior (cron jobs, timers, triggers)
```

### 3. Forbidden Transition Detection

```
For each (from_state, to_state) pair:
  If NEVER observed in production history:
    Attempt in sandbox
    If rejected → Guard clause (document error message)
    If accepted → Rare valid path (add to tests)
```

### 4. Conditional Rule Mining (Decision Trees)

For nullable columns with mixed NULL/non-NULL:

```python
# Train decision tree predicting NULL vs non-NULL
# Features = other columns in same table
# Extract rules: "X is NULL when Y = 'Administrative'"
```

### 5. Symbolic Regression for Formulas

```python
# Run 10,000 experiments varying inputs
# Capture (input, output) pairs
# Apply symbolic regression (PySR, gplearn)
# Validate formula against held-out cases
```

### 6. Immutability Classification

Distinguish:
- **IMMUTABLE**: Never changes (posted transaction amount)
- **MUTABLE**: Changes in workflow (status)
- **APPEND-ONLY**: Corrections are new records, not edits

---

## Workflow Patterns

### Pattern 1: Initial Discovery Sprint

```
/blackbox-init
    ↓
/schema-extract → schema-analyst
    ↓
/data-archaeology → data-archaeologist
    ↓
/discover-operations → operation catalog
    ↓
/blackbox-status → review coverage
```

### Pattern 2: Deep Operation Investigation

```
/investigate-operation "Post Invoice"
    ↓
behavioral-mapper executes SAD loops
    ↓
Discovers: 7 tables affected, 3 calculations, 2 state transitions
    ↓
/extract-formula "Post Invoice" "invoice_total"
    ↓
/map-state-machine "Invoice"
```

### Pattern 3: Unknown Hunting

```
/hunt-unknowns
    ↓
Findings: ghost table, midnight job, config-dependent path
    ↓
For each unknown:
    Create investigation in unknowns/investigations/
    Form hypotheses
    Design experiments
    Test and document
```

### Pattern 4: Validation Loop

```
/generate-golden-tests "Invoice Operations"
    ↓
Implement replica component
    ↓
/validate "Invoice Operations" --against=replica
    ↓
Fix divergences
    ↓
Repeat until 100% pass
```

---

## Configuration Reference

`.blackbox/config.yaml`:

```yaml
version: "1.0"

target:
  name: "Legacy Accounting System"
  type: "database-app"  # database-app | web-app | api-service
  description: "Invoice and case management system"

database:
  type: "sqlite"        # sqlite | postgres | mysql
  connection: "path/to/database.db"
  backup_before_experiment: true
  table_filter: null    # List of tables to include (null = all)

sandbox:
  strategy: "database-copy"  # database-copy | docker | none
  reset_command: null        # Custom reset command if needed

exploration:
  snapshot_format: "json"    # json | pickle
  diff_sensitivity: "field"  # row | field | value
  auto_snapshot: true
  verbose_logging: true
```

---

## Context Management

### Problem

200K token context limit, but exploration generates massive data.

### Solution

1. **Agents load only what they need** — Schema analyst loads schema files, not operation specs
2. **Findings immediately persisted** — Every discovery → YAML/Markdown file
3. **Searchable indexes** — Grep knowledge base, don't load everything
4. **Progressive summarization** — Detail in files, summary in context

---

## Critical Reminders

1. **Triggers are invisible business logic** — Always extract and analyze them
2. **Reports reveal hidden calculations** — Analyze report outputs for business rules
3. **Configuration is code** — Test across configuration permutations
4. **Absence is signal** — Never-observed transitions define forbidden paths
5. **No schema refactoring** — Replicate exactly first, improve never (or later)
6. **The data is the truth** — When in doubt, query production data patterns

---

## Integration with Existing Skills

| Existing Skill | Integration |
|----------------|-------------|
| `parallel-orchestrator` | Large exploration tasks across workers |
| `adversarial-analysis` | Edge case hypothesis generation |
| `repo-xray` | If source code available, use for warm start |
| `deep-research` | Research similar systems for context |

---

## Phase 2 Adaptation Points

When target system is provided, update:

1. **Database adapter** — Set `database.type` in config
2. **Connection string** — Set `database.connection`
3. **UI automation** — Add `ui.type` if applicable
4. **Sandbox strategy** — Configure reset mechanism
5. **Custom operations** — Add system-specific operation discovery patterns

---

## Summary

This framework enables systematic reverse-engineering through:

1. **Observe everything** before changing anything
2. **Experiment systematically** with SAD loops
3. **Build your theory** of behavior from observations
4. **Validate continuously** against captured behavior
5. **Hunt for unknowns** through anomaly detection and permutation
6. **Build in dependency order**, risk-first within levels

The work is methodical. The iterations are many. With unlimited iteration budget and binary success criteria, the winning strategy is **methodical exhaustion, not clever shortcuts**.
