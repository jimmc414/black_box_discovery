# Black Box Discovery - Claude Code Deployment Package

This folder contains all Claude Code components for the Black Box Discovery Framework.

## Contents

```
claude-deployment/
├── agents/                    # Specialist subagents
│   ├── blackbox-orchestrator.md
│   ├── blackbox-schema-analyst.md
│   ├── blackbox-behavioral-mapper.md
│   ├── blackbox-formula-extractor.md
│   ├── blackbox-unknown-hunter.md
│   └── blackbox-validator.md
├── skills/
│   └── blackbox/
│       └── SKILL.md           # Main skill documentation
├── commands/                  # User-invocable commands
│   ├── blackbox-init.md
│   ├── blackbox-status.md
│   ├── blackbox-explore.md
│   ├── schema-extract.md
│   ├── investigate-operation.md
│   └── hunt-unknowns.md
├── hooks/                     # (empty - for future use)
├── docs/
│   └── claude_reference_guide.md  # Complete framework documentation
├── install.sh                 # Linux/macOS installer
├── install.ps1                # Windows PowerShell installer
└── README.md                  # This file
```

## Installation

### Linux/macOS

```bash
chmod +x install.sh
./install.sh
```

### Windows (PowerShell)

```powershell
.\install.ps1
```

### Manual Installation

Copy the contents to your Claude Code configuration directory:

```bash
# Copy agents
cp agents/*.md ~/.claude/agents/

# Copy skills
mkdir -p ~/.claude/skills/blackbox
cp skills/blackbox/*.md ~/.claude/skills/blackbox/

# Copy commands
cp commands/*.md ~/.claude/commands/
```

## Components Overview

### Agents

| Agent | Purpose |
|-------|---------|
| `blackbox-orchestrator` | Master coordinator for exploration sessions |
| `blackbox-schema-analyst` | Database schema extraction specialist |
| `blackbox-behavioral-mapper` | SAD loop execution for operation mapping |
| `blackbox-formula-extractor` | Calculation reverse-engineering |
| `blackbox-unknown-hunter` | Finding unknown unknowns |
| `blackbox-validator` | Equivalence validation |

### Commands

| Command | Purpose |
|---------|---------|
| `/blackbox-init` | Initialize exploration infrastructure |
| `/blackbox-status` | Show progress dashboard |
| `/blackbox-explore` | Master orchestration session |
| `/schema-extract` | Extract database schema |
| `/investigate-operation <name>` | Deep operation investigation |
| `/hunt-unknowns` | Search for unknown behavior |

### Skill

The `blackbox` skill provides:
- SAD loop methodology documentation
- CLI command reference
- Artifact structure specification
- Key technique summaries

## Prerequisites

1. **Python Package**: Install the blackbox-discovery Python package:
   ```bash
   pip install -e /path/to/black_box_discovery
   ```

2. **Claude Code**: Have Claude Code CLI installed and configured

## Usage

After installation:

1. Navigate to your target system directory
2. Run `/blackbox-init` to initialize exploration
3. Use `/blackbox-explore` to start the exploration workflow

## Documentation

See `docs/claude_reference_guide.md` for complete framework documentation including:
- Core methodology (SAD loops)
- Component architecture
- All commands and agents
- Key techniques
- Workflow patterns
