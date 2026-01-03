# Black Box Discovery Skill

Systematic reverse-engineering framework for legacy systems. Use when exploring, documenting, or replicating black box systems.

## Triggers

Use this skill when:
- User mentions "black box", "legacy system", "reverse engineering"
- User needs to understand system behavior without source code
- User wants to replicate functionality from an existing system
- User asks about SAD loops, snapshots, or behavioral mapping

## Core Methodology: SAD Loop

Every behavioral discovery follows Snapshot-Action-Diff:

1. **Snapshot** — Capture complete system state
2. **Action** — Execute the operation under investigation
3. **Diff** — Compare before/after states

```bash
# Using the CLI
blackbox snapshot capture --name before_operation
# ... execute operation ...
blackbox snapshot capture --name after_operation
blackbox snapshot diff before_operation after_operation
```

## Available Commands

### Initialization
- `/blackbox-init` — Initialize exploration infrastructure
- `/blackbox-status` — Show progress dashboard
- `/blackbox-explore` — Master orchestration session

### Discovery
- `/schema-extract` — Extract complete database schema
- `/data-archaeology` — Mine data patterns for rules
- `/discover-operations` — Build operation catalog

### Behavioral Mapping
- `/investigate-operation <name>` — Deep SAD loop investigation
- `/extract-formula <op> <calc>` — Reverse-engineer calculation
- `/map-state-machine <entity>` — Extract state transitions

### Unknown Discovery
- `/hunt-unknowns` — Systematic search for unknown unknowns

### Validation
- `/generate-golden-tests <scope>` — Create test cases
- `/validate <scope>` — Run equivalence tests

## CLI Commands

```bash
blackbox init <path> --name "Name" --database sqlite
blackbox snapshot capture --name <name>
blackbox snapshot diff <before> <after>
blackbox snapshot list
blackbox reset [--snapshot-id <id>]
blackbox status
blackbox schema
```

## Artifact Structure

Explorations create this structure:

```
blackbox-exploration/
├── .blackbox/          # Config, session, coverage
├── experiments/        # SAD loop logs
├── schema/             # Database structure
├── entities/           # Entity specifications
├── operations/         # Behavioral specs
├── unknowns/           # Open questions
└── validation/         # Golden tests
```

## Key Techniques

### Ghost Table Detection
Tables written to but not UI-visible = background processes.

### Do Nothing Test
Leave sandbox running, diff after 24 hours. Any changes = autonomous behavior.

### Forbidden Transitions
States that never occur in production history = business rules (guard clauses).

### Symbolic Regression
Run thousands of input variations, apply regression to derive formulas.

## Strategic Constraints

Always remember:
1. **No alternatives exist** — Don't suggest migrations or pivots
2. **Unlimited iteration** — 100 failures before success is acceptable
3. **Binary success** — 95% is failure; must be 100% equivalent

## Reference

See `/mnt/c/python/black_box_discovery/claude_reference_guide.md` for complete documentation.
