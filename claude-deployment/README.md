# Black Box Discovery Framework - Deployment Package

A universal, customizable framework for reverse-engineering black box systems.

## What's Included

```
claude-deployment/
├── agents/                    # Specialist AI agents
│   ├── blackbox-orchestrator.md
│   ├── blackbox-schema-analyst.md
│   ├── blackbox-behavioral-mapper.md
│   ├── blackbox-formula-extractor.md
│   ├── blackbox-unknown-hunter.md
│   └── blackbox-validator.md
│
├── skills/blackbox/
│   └── SKILL.md               # Core skill definition
│
├── commands/                  # User-invocable commands
│   ├── blackbox-init.md
│   ├── blackbox-status.md
│   ├── blackbox-explore.md
│   ├── schema-extract.md
│   ├── investigate-operation.md
│   └── hunt-unknowns.md
│
├── profiles/                  # Domain-specific configurations
│   ├── generic.yaml           # Blank template
│   ├── accounting.yaml        # Financial systems
│   ├── case-management.yaml   # Case/ticket systems
│   ├── ecommerce.yaml         # Online retail
│   └── crm.yaml               # Customer management
│
├── templates/
│   ├── QUICK_START.md         # Quick start worksheet
│   └── new-profile-template.yaml
│
├── docs/
│   ├── INSTRUCTIONS.md        # Universal instructions
│   └── claude_reference_guide.md
│
├── customization/             # (for user customizations)
├── hooks/                     # (for future hooks)
│
├── CUSTOMIZATION_GUIDE.md     # How to customize
├── install.sh                 # Linux/macOS installer
├── install.ps1                # Windows installer
└── README.md                  # This file
```

## Installation

### Automated

**Linux/macOS:**
```bash
chmod +x install.sh
./install.sh
```

**Windows PowerShell:**
```powershell
.\install.ps1
```

### Manual

```bash
# Copy components to Claude Code config
cp -r agents/*.md ~/.claude/agents/
mkdir -p ~/.claude/skills/blackbox
cp -r skills/blackbox/*.md ~/.claude/skills/blackbox/
cp -r commands/*.md ~/.claude/commands/

# Optional: Copy profiles for reference
cp -r profiles ~/.claude/
```

## Quick Start

1. **Install the Python package:**
   ```bash
   pip install -e /path/to/black_box_discovery
   ```

2. **Initialize exploration:**
   ```bash
   cd /path/to/target/system
   blackbox init . --name "System Name" --database sqlite
   ```

3. **Start exploring:**
   ```
   /blackbox-explore
   ```

## Customization

### Using Profiles

Profiles configure the framework for specific domains:

| Profile | Use For |
|---------|---------|
| `generic` | Unknown systems (start here) |
| `accounting` | GL, AP, AR, financial |
| `case-management` | Legal, support tickets |
| `ecommerce` | Online retail, orders |
| `crm` | Sales, customer data |

### Creating Custom Profiles

1. Copy the template:
   ```bash
   cp templates/new-profile-template.yaml profiles/my-domain.yaml
   ```

2. Customize vocabulary, operations, invariants

3. Use during initialization:
   ```bash
   blackbox init . --profile my-domain
   ```

See `CUSTOMIZATION_GUIDE.md` for detailed instructions.

## Core Methodology

### SAD Loop (Snapshot-Action-Diff)

The fundamental discovery pattern:

```
1. SNAPSHOT — Capture system state
2. ACTION   — Execute operation
3. DIFF     — Compare before/after
```

Every behavior is discovered through controlled experimentation.

### Strategic Constraints

```
• No alternatives exist — Don't suggest migrations or pivots
• Unlimited iteration — 100 failures then success is acceptable
• Binary success — 95% equivalent is failure
```

## Components

### Commands

| Command | Purpose |
|---------|---------|
| `/blackbox-init` | Initialize exploration |
| `/blackbox-status` | Progress dashboard |
| `/blackbox-explore` | Master orchestration |
| `/schema-extract` | Extract database schema |
| `/investigate-operation` | Deep operation mapping |
| `/hunt-unknowns` | Find hidden behavior |

### Agents

| Agent | Role |
|-------|------|
| `orchestrator` | Coordinates exploration |
| `schema-analyst` | Database structure expert |
| `behavioral-mapper` | SAD loop specialist |
| `formula-extractor` | Calculation reverse-engineering |
| `unknown-hunter` | Finds hidden behavior |
| `validator` | Equivalence testing |

## Documentation

- **`docs/INSTRUCTIONS.md`** — Universal exploration instructions
- **`docs/claude_reference_guide.md`** — Complete framework reference
- **`CUSTOMIZATION_GUIDE.md`** — How to customize for your domain
- **`templates/QUICK_START.md`** — Worksheet for new explorations

## Key Principles

1. **Triggers are hidden logic** — Always extract and analyze
2. **Data is truth** — Database state is objective reality
3. **Absence is signal** — What never happens defines rules
4. **Document immediately** — Persist every discovery
5. **Iterate relentlessly** — Each experiment teaches

## Requirements

- Python 3.9+
- Claude Code CLI
- Database access to target system
- Sandbox/test environment (recommended)

## License

MIT
