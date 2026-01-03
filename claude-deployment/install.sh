#!/bin/bash
#
# Black Box Discovery Framework - Claude Code Components Installer
#
# This script installs the Claude Code components (agents, skills, commands)
# to your ~/.claude directory.
#
# Usage:
#   ./install.sh           # Install to default ~/.claude
#   ./install.sh /path     # Install to custom path
#

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Determine installation path
CLAUDE_DIR="${1:-$HOME/.claude}"

echo -e "${GREEN}Black Box Discovery Framework - Claude Code Installer${NC}"
echo "========================================================"
echo ""
echo "Installation target: $CLAUDE_DIR"
echo ""

# Check if Claude directory exists
if [ ! -d "$CLAUDE_DIR" ]; then
    echo -e "${YELLOW}Warning: $CLAUDE_DIR does not exist.${NC}"
    read -p "Create it? (y/n) " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        mkdir -p "$CLAUDE_DIR"/{agents,skills,commands,rules}
        echo -e "${GREEN}Created $CLAUDE_DIR${NC}"
    else
        echo -e "${RED}Aborted.${NC}"
        exit 1
    fi
fi

# Get script directory
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# Install agents
echo "Installing agents..."
mkdir -p "$CLAUDE_DIR/agents"
for agent in "$SCRIPT_DIR/agents/"*.md; do
    if [ -f "$agent" ]; then
        cp "$agent" "$CLAUDE_DIR/agents/"
        echo "  ✓ $(basename "$agent")"
    fi
done

# Install skills
echo "Installing skills..."
mkdir -p "$CLAUDE_DIR/skills/blackbox"
for skill in "$SCRIPT_DIR/skills/blackbox/"*.md; do
    if [ -f "$skill" ]; then
        cp "$skill" "$CLAUDE_DIR/skills/blackbox/"
        echo "  ✓ blackbox/$(basename "$skill")"
    fi
done

# Install commands
echo "Installing commands..."
mkdir -p "$CLAUDE_DIR/commands"
for cmd in "$SCRIPT_DIR/commands/"*.md; do
    if [ -f "$cmd" ]; then
        cp "$cmd" "$CLAUDE_DIR/commands/"
        echo "  ✓ $(basename "$cmd")"
    fi
done

# Install hooks (if any)
if [ -d "$SCRIPT_DIR/hooks" ] && [ "$(ls -A "$SCRIPT_DIR/hooks" 2>/dev/null)" ]; then
    echo "Installing hooks..."
    mkdir -p "$CLAUDE_DIR/rules"
    for hook in "$SCRIPT_DIR/hooks/"*.md; do
        if [ -f "$hook" ]; then
            cp "$hook" "$CLAUDE_DIR/rules/"
            echo "  ✓ $(basename "$hook")"
        fi
    done
fi

echo ""
echo -e "${GREEN}Installation complete!${NC}"
echo ""
echo "Installed components:"
echo "  - 6 agents (blackbox-*)"
echo "  - 1 skill (blackbox)"
echo "  - 6 commands (/blackbox-*, /schema-extract, /investigate-operation, /hunt-unknowns)"
echo ""
echo "Next steps:"
echo "  1. Install the Python package: pip install -e /path/to/black_box_discovery"
echo "  2. Use /blackbox-init to start a new exploration"
echo "  3. Read docs/claude_reference_guide.md for full documentation"
echo ""
