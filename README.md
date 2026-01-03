# Black Box Discovery Framework

A systematic reverse-engineering framework for legacy systems. Extract behavior from systems you can't see inside.

## Overview

When you need to replicate a legacy system but have:
- ✗ No source code
- ✗ No documentation
- ✗ No original developers
- ✓ Full database access
- ✓ Ability to trigger operations

This framework provides a methodical approach to discover, document, and validate system behavior through controlled experimentation.

## Installation

```bash
# Basic installation
pip install -e .

# With PostgreSQL support
pip install -e ".[postgres]"

# With all extras
pip install -e ".[all]"
```

## Quick Start

### 1. Initialize Exploration

```bash
blackbox init ./my-project --name "Legacy System" --database sqlite --connection ./legacy.db
```

This creates the exploration directory structure:

```
my-project/
└── blackbox-exploration/
    ├── .blackbox/           # Configuration
    ├── experiments/         # Experiment logs
    ├── schema/              # Schema documentation
    ├── operations/          # Behavioral specifications
    └── validation/          # Test cases
```

### 2. Capture Baseline

```bash
blackbox snapshot capture --name baseline
```

### 3. Explore with Claude Code

Use the integrated Claude Code commands:

```
/blackbox-explore     # Start exploration session
/schema-extract       # Extract database schema
/investigate-operation "Create Invoice"  # Map operation behavior
```

## Core Methodology: SAD Loop

**S**napshot → **A**ction → **D**iff

1. **Snapshot**: Capture system state before operation
2. **Action**: Execute the operation under investigation
3. **Diff**: Compare before/after states

This reveals exactly what each operation does, including hidden side effects.

## Commands

| Command | Description |
|---------|-------------|
| `blackbox init` | Initialize exploration |
| `blackbox snapshot capture` | Capture system state |
| `blackbox snapshot diff` | Compare two snapshots |
| `blackbox snapshot list` | List available snapshots |
| `blackbox reset` | Reset to baseline |
| `blackbox status` | Show exploration progress |
| `blackbox schema` | Extract database schema |

## Claude Code Integration

This framework includes Claude Code skills, commands, and agents:

### Commands (User Entry Points)
- `/blackbox-init` — Initialize exploration
- `/blackbox-explore` — Master orchestration
- `/investigate-operation` — Deep operation mapping
- `/hunt-unknowns` — Find unknown unknowns
- `/validate` — Run equivalence tests

### Agents (Specialists)
- `blackbox-orchestrator` — Coordinates exploration
- `blackbox-schema-analyst` — Schema extraction
- `blackbox-behavioral-mapper` — SAD loop execution
- `blackbox-formula-extractor` — Calculation reverse-engineering

## Key Concepts

### Operations
Discrete actions the system can perform (Create Invoice, Apply Payment, etc.)

### Entities
Data objects with lifecycle (Invoice, Case, Customer)

### State Machines
Status transitions for entities (Draft → Posted → Paid)

### Formulas
Calculations performed by the system (tax, totals, fees)

### Unknowns
Behavior we don't yet understand (background jobs, hidden triggers)

## Artifact Types

| Directory | Contains |
|-----------|----------|
| `schema/` | Table structures, relationships, constraints |
| `operations/` | Behavioral specifications per operation |
| `entities/` | Entity definitions with state machines |
| `experiments/` | SAD loop execution logs |
| `unknowns/` | Open questions and investigations |
| `validation/` | Golden tests and results |

## Configuration

Edit `.blackbox/config.yaml`:

```yaml
version: "1.0"

target:
  name: "Legacy Accounting System"
  type: "database-app"

database:
  type: "sqlite"
  connection: "./legacy.db"
  backup_before_experiment: true

exploration:
  snapshot_format: "json"
  diff_sensitivity: "field"
```

## Supported Databases

- SQLite (built-in)
- PostgreSQL (with `[postgres]` extra)
- MySQL (with `[mysql]` extra)

## Philosophy

> *There is no alternative system, no vendor path, no fallback. 100 failed attempts followed by success is acceptable. Focus entirely on systematic reverse-engineering that maximizes eventual success probability, not speed to first attempt.*

This framework is designed for the hard case: you **must** replicate the system, and you have unlimited patience but binary success criteria.

## Documentation

- `claude_reference_guide.md` — Complete framework guide for Claude Code
- `CLAUDE.md` — Quick reference for development

## License

MIT
