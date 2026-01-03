#
# Black Box Discovery Framework - Claude Code Components Installer (Windows)
#
# This script installs the Claude Code components (agents, skills, commands)
# to your ~/.claude directory.
#
# Usage:
#   .\install.ps1           # Install to default ~/.claude
#   .\install.ps1 -Path C:\path  # Install to custom path
#

param(
    [string]$Path = "$env:USERPROFILE\.claude"
)

$ErrorActionPreference = "Stop"

Write-Host "Black Box Discovery Framework - Claude Code Installer" -ForegroundColor Green
Write-Host "========================================================"
Write-Host ""
Write-Host "Installation target: $Path"
Write-Host ""

# Check if Claude directory exists
if (-not (Test-Path $Path)) {
    Write-Host "Warning: $Path does not exist." -ForegroundColor Yellow
    $response = Read-Host "Create it? (y/n)"
    if ($response -eq 'y' -or $response -eq 'Y') {
        New-Item -ItemType Directory -Path "$Path\agents" -Force | Out-Null
        New-Item -ItemType Directory -Path "$Path\skills" -Force | Out-Null
        New-Item -ItemType Directory -Path "$Path\commands" -Force | Out-Null
        New-Item -ItemType Directory -Path "$Path\rules" -Force | Out-Null
        Write-Host "Created $Path" -ForegroundColor Green
    } else {
        Write-Host "Aborted." -ForegroundColor Red
        exit 1
    }
}

# Get script directory
$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path

# Install agents
Write-Host "Installing agents..."
New-Item -ItemType Directory -Path "$Path\agents" -Force | Out-Null
Get-ChildItem "$ScriptDir\agents\*.md" | ForEach-Object {
    Copy-Item $_.FullName "$Path\agents\"
    Write-Host "  ✓ $($_.Name)"
}

# Install skills
Write-Host "Installing skills..."
New-Item -ItemType Directory -Path "$Path\skills\blackbox" -Force | Out-Null
Get-ChildItem "$ScriptDir\skills\blackbox\*.md" | ForEach-Object {
    Copy-Item $_.FullName "$Path\skills\blackbox\"
    Write-Host "  ✓ blackbox/$($_.Name)"
}

# Install commands
Write-Host "Installing commands..."
New-Item -ItemType Directory -Path "$Path\commands" -Force | Out-Null
Get-ChildItem "$ScriptDir\commands\*.md" | ForEach-Object {
    Copy-Item $_.FullName "$Path\commands\"
    Write-Host "  ✓ $($_.Name)"
}

# Install hooks (if any)
if (Test-Path "$ScriptDir\hooks") {
    $hooks = Get-ChildItem "$ScriptDir\hooks\*.md" -ErrorAction SilentlyContinue
    if ($hooks) {
        Write-Host "Installing hooks..."
        New-Item -ItemType Directory -Path "$Path\rules" -Force | Out-Null
        $hooks | ForEach-Object {
            Copy-Item $_.FullName "$Path\rules\"
            Write-Host "  ✓ $($_.Name)"
        }
    }
}

Write-Host ""
Write-Host "Installation complete!" -ForegroundColor Green
Write-Host ""
Write-Host "Installed components:"
Write-Host "  - 6 agents (blackbox-*)"
Write-Host "  - 1 skill (blackbox)"
Write-Host "  - 6 commands (/blackbox-*, /schema-extract, /investigate-operation, /hunt-unknowns)"
Write-Host ""
Write-Host "Next steps:"
Write-Host "  1. Install the Python package: pip install -e /path/to/black_box_discovery"
Write-Host "  2. Use /blackbox-init to start a new exploration"
Write-Host "  3. Read docs/claude_reference_guide.md for full documentation"
Write-Host ""
