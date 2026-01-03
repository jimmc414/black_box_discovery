# Black Box Discovery Framework

## Quick Reference

This is the Python tooling package for the Black Box Discovery Framework.
For comprehensive framework documentation, see `claude_reference_guide.md`.

## What This Is

A systematic reverse-engineering toolkit for legacy systems. The framework treats target systems as black boxes to be modeled through controlled experimentation (SAD loops: Snapshot-Action-Diff).

## Development

```bash
# Install in development mode
pip install -e ".[dev]"

# Run CLI
blackbox --help

# Run tests
pytest
```

## Package Structure

```
blackbox/
├── core/           # Snapshot, diff, experiment, reset
├── adapters/       # Database adapters (SQLite, Postgres, etc.)
├── cli.py          # Click CLI entry point
└── templates/      # Jinja2 templates for artifacts
```

## Key Commands

```bash
blackbox init <path> --name "System Name"  # Initialize
blackbox snapshot capture --name baseline   # Capture state
blackbox snapshot diff <a> <b>              # Compare states
blackbox reset                              # Reset to baseline
blackbox status                             # Show progress
blackbox schema                             # Extract schema
```

## Integration

This package is used by:
- Skills in `~/.claude/skills/blackbox/`
- Commands in `~/.claude/commands/blackbox-*.md`
- Agents in `~/.claude/agents/blackbox-*.md`

## Core Patterns

1. **SAD Loop** — Snapshot before, action, snapshot after, diff
2. **Artifacts** — All discoveries persisted to `blackbox-exploration/`
3. **Adapters** — Pluggable database connectors
4. **Experiments** — Logged for reproducibility and searchability

## Important Files

- `claude_reference_guide.md` — Complete framework documentation
- `pyproject.toml` — Package configuration and dependencies
- `blackbox/core/snapshot.py` — State capture logic
- `blackbox/core/diff.py` — Change detection
- `blackbox/adapters/sqlite.py` — SQLite adapter (reference implementation)
