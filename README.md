# Black Box Discovery

Reverse-engineer legacy systems through controlled database experimentation.

## Problem

You need to replicate a legacy system. You have read access to the production database and a sandbox environment, but no source code, no documentation, and no one who remembers how it works.

The traditional approach—read the code, understand the logic, reimplement—is unavailable. You need a different method.

## Approach

Treat the system as a black box. Instead of reading code, run experiments:

1. Capture database state
2. Trigger an operation
3. Capture database state again
4. Diff the states

The diff reveals exactly what the operation did—every table touched, every column modified, every side effect. Repeat systematically across all operations, input variations, and edge cases until the behavior is fully mapped.

This is the SAD loop: **S**napshot, **A**ction, **D**iff.

## Installation

Requires Python 3.9+.

```bash
pip install -e .
```

Optional database drivers:

```bash
pip install -e ".[postgres]"   # PostgreSQL
pip install -e ".[mysql]"      # MySQL
pip install -e ".[all]"        # Everything
```

## Usage

Initialize an exploration:

```bash
blackbox init ./target --name "Legacy System" --database sqlite --connection ./legacy.db
```

Capture a baseline snapshot:

```bash
blackbox snapshot capture --name baseline
```

After executing an operation in the system:

```bash
blackbox snapshot capture --name after_operation
blackbox snapshot diff baseline after_operation
```

The diff output shows every change: inserts, updates, deletes, by table and column.

## CLI Commands

| Command | Purpose |
|---------|---------|
| `blackbox init` | Create exploration directory structure |
| `blackbox snapshot capture` | Capture current database state |
| `blackbox snapshot diff` | Compare two snapshots |
| `blackbox snapshot list` | List captured snapshots |
| `blackbox reset` | Restore database to a snapshot |
| `blackbox status` | Show exploration progress |
| `blackbox schema` | Extract and display schema |

## How It Works

### Snapshots

A snapshot serializes the complete database state to JSON. Each table becomes a key, each row a dictionary. Snapshots are checksummed for integrity.

### Diffs

Diff computation uses structural comparison (via `deepdiff`). Changes are categorized: inserts, updates, deletes. Each change includes the full path, old value, new value, and inferred table/column.

### Adapters

Database-specific adapters handle state capture and restoration. SQLite is built-in. PostgreSQL and MySQL require their respective drivers.

### Experiment Log

Every SAD loop execution is logged with:
- Operation name and variant
- Input values
- Snapshot IDs (before/after)
- Observations
- Conclusions

Logs are append-only JSONL for searchability.

## Claude Code Integration

The framework includes Claude Code components for AI-assisted exploration.

### Commands

| Command | Purpose |
|---------|---------|
| `/blackbox-init` | Initialize with guided setup |
| `/blackbox-explore` | Orchestrated exploration session |
| `/blackbox-status` | Progress dashboard |
| `/schema-extract` | Deep schema analysis |
| `/investigate-operation` | SAD loop with systematic variation |
| `/hunt-unknowns` | Find background jobs, triggers, hidden logic |

### Agents

| Agent | Specialization |
|-------|----------------|
| `blackbox-orchestrator` | Sequences exploration phases |
| `blackbox-schema-analyst` | Schema extraction, relationship inference |
| `blackbox-behavioral-mapper` | SAD loop execution |
| `blackbox-formula-extractor` | Reverse-engineers calculations |
| `blackbox-unknown-hunter` | Finds undocumented behavior |
| `blackbox-validator` | Equivalence testing |

### Skill

The `blackbox` skill provides methodology documentation and templates.

Components are installed via the deployment package in `claude-deployment/`.

## Project Structure

```
blackbox/
├── core/
│   ├── config.py      # Configuration management
│   ├── snapshot.py    # State capture
│   ├── diff.py        # Change detection
│   ├── experiment.py  # Experiment logging
│   └── reset.py       # State restoration
├── adapters/
│   ├── base.py        # Abstract adapter interface
│   └── sqlite.py      # SQLite implementation
└── cli.py             # Click-based CLI
```

## Exploration Artifacts

When exploring a target system, artifacts are stored in `blackbox-exploration/`:

```
blackbox-exploration/
├── .blackbox/         # Config, session state, coverage
├── schema/            # Table structures, relationships, triggers
├── operations/        # Behavioral specifications
├── experiments/       # SAD loop logs
├── unknowns/          # Unresolved questions
└── validation/        # Golden tests, results
```

## Configuration

`.blackbox/config.yaml`:

```yaml
version: "1.0"

target:
  name: "System Name"
  type: "database-app"

database:
  type: "sqlite"
  connection: "./database.db"
  backup_before_experiment: true

exploration:
  snapshot_format: "json"
  diff_sensitivity: "field"
```

## Limitations

- No UI automation built-in (database-focused)
- Snapshot size scales with database size
- Requires ability to reset sandbox state
- Does not handle non-deterministic behavior (timestamps, random IDs must be filtered)

## Design Constraints

The framework assumes:

- No alternative exists—migration, vendor replacement, and pivots are not options
- Iteration is unlimited—100 failed attempts followed by success is acceptable
- Success is binary—95% functional equivalence is failure

These constraints inform every design decision. Speed to first attempt is irrelevant. Eventual success probability is everything.

## License

MIT
