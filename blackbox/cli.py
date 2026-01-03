"""
Command-line interface for Black Box Discovery.

Provides commands for initializing explorations, capturing snapshots,
computing diffs, and managing the exploration lifecycle.
"""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path
from typing import Optional

import click
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.tree import Tree

console = Console()


@click.group()
@click.version_option(version="0.1.0", prog_name="blackbox")
def main():
    """
    Black Box Discovery - Reverse-engineering framework for legacy systems.

    This tool helps you systematically explore and document the behavior
    of black box systems through controlled experimentation.

    Core methodology: SAD (Snapshot-Action-Diff)
    1. Snapshot: Capture system state
    2. Action: Execute operation
    3. Diff: Compare before/after states
    """
    pass


@main.command()
@click.argument("path", type=click.Path(), default=".")
@click.option("--name", "-n", prompt="Target system name", help="Human-readable name")
@click.option(
    "--type",
    "-t",
    "target_type",
    type=click.Choice(["database-app", "web-app", "desktop-app", "api-service"]),
    default="database-app",
    help="Type of target system",
)
@click.option(
    "--database",
    "-d",
    type=click.Choice(["sqlite", "postgres", "mysql", "none"]),
    default="sqlite",
    help="Database type",
)
@click.option("--connection", "-c", help="Database connection string or path")
def init(path: str, name: str, target_type: str, database: str, connection: Optional[str]):
    """
    Initialize a new Black Box exploration.

    Creates the exploration directory structure and configuration files.
    """
    from blackbox.core.config import create_default_config, save_config

    exploration_path = Path(path) / "blackbox-exploration"

    if exploration_path.exists():
        if not click.confirm(f"Exploration already exists at {exploration_path}. Reinitialize?"):
            console.print("[yellow]Aborted.[/yellow]")
            return

    console.print(f"\n[bold blue]Initializing Black Box exploration:[/bold blue] {name}\n")

    # Create directory structure
    dirs = [
        ".blackbox",
        "infrastructure/snapshots",
        "infrastructure/backups",
        "experiments",
        "schema",
        "entities",
        "operations",
        "dependencies/graphs",
        "unknowns",
        "validation/golden-tests",
        "validation/results",
        "reports",
    ]

    for dir_name in dirs:
        dir_path = exploration_path / dir_name
        dir_path.mkdir(parents=True, exist_ok=True)
        console.print(f"  [green]✓[/green] Created {dir_name}/")

    # Create configuration
    config = create_default_config(
        name=name,
        target_type=target_type,
        database_type=database if database != "none" else "",
        database_connection=connection or "",
    )

    config_path = exploration_path / ".blackbox" / "config.yaml"
    save_config(config, config_path)
    console.print(f"  [green]✓[/green] Created .blackbox/config.yaml")

    # Create initial files
    _create_initial_files(exploration_path)

    console.print(f"\n[bold green]✓ Exploration initialized at {exploration_path}[/bold green]")
    console.print("\nNext steps:")
    console.print("  1. Configure database connection in .blackbox/config.yaml")
    console.print("  2. Run 'blackbox snapshot capture --name baseline' to capture baseline")
    console.print("  3. Begin exploration with /blackbox-explore in Claude Code")


def _create_initial_files(exploration_path: Path):
    """Create initial documentation files."""

    # Coverage tracking
    coverage = {
        "tables_analyzed": [],
        "operations_mapped": [],
        "state_machines_extracted": [],
        "formulas_extracted": [],
        "unknowns_resolved": [],
    }
    with open(exploration_path / ".blackbox" / "coverage.json", "w") as f:
        json.dump(coverage, f, indent=2)
    console.print("  [green]✓[/green] Created .blackbox/coverage.json")

    # Session state
    session = {"current_phase": "discovery", "last_activity": None}
    with open(exploration_path / ".blackbox" / "session.json", "w") as f:
        json.dump(session, f, indent=2)
    console.print("  [green]✓[/green] Created .blackbox/session.json")

    # Progress report placeholder
    progress = """# Exploration Progress

## Overview

- **Phase:** Discovery
- **Tables Analyzed:** 0
- **Operations Mapped:** 0
- **Validation Coverage:** 0%

## Recent Activity

_No activity yet._

## Open Questions

_None yet._
"""
    with open(exploration_path / "reports" / "progress.md", "w") as f:
        f.write(progress)
    console.print("  [green]✓[/green] Created reports/progress.md")


@main.group()
def snapshot():
    """Manage system state snapshots."""
    pass


@snapshot.command("capture")
@click.option("--name", "-n", required=True, help="Name for this snapshot")
@click.option("--path", "-p", type=click.Path(exists=True), default=".", help="Exploration path")
def snapshot_capture(name: str, path: str):
    """Capture a snapshot of the current system state."""
    from blackbox.core.config import load_config
    from blackbox.core.snapshot import SnapshotManager

    exploration_path = _find_exploration_path(path)
    if not exploration_path:
        console.print("[red]Error: No blackbox-exploration directory found[/red]")
        sys.exit(1)

    try:
        config = load_config(exploration_path.parent)
        manager = SnapshotManager(exploration_path, config)

        console.print(f"[blue]Capturing snapshot:[/blue] {name}")
        snapshot = manager.capture(name)

        console.print(f"[green]✓ Snapshot captured:[/green] {snapshot.id}")
        console.print(f"  Checksum: {snapshot.checksum}")
        console.print(f"  Tables: {len(snapshot.data)}")

    except Exception as e:
        console.print(f"[red]Error capturing snapshot: {e}[/red]")
        sys.exit(1)


@snapshot.command("list")
@click.option("--path", "-p", type=click.Path(exists=True), default=".", help="Exploration path")
def snapshot_list(path: str):
    """List all available snapshots."""
    from blackbox.core.config import load_config
    from blackbox.core.snapshot import SnapshotManager

    exploration_path = _find_exploration_path(path)
    if not exploration_path:
        console.print("[red]Error: No blackbox-exploration directory found[/red]")
        sys.exit(1)

    try:
        config = load_config(exploration_path.parent)
        manager = SnapshotManager(exploration_path, config)
        snapshots = manager.list()

        if not snapshots:
            console.print("[yellow]No snapshots found.[/yellow]")
            return

        table = Table(title="Snapshots")
        table.add_column("ID", style="cyan")
        table.add_column("Name", style="green")
        table.add_column("Timestamp")
        table.add_column("Checksum")

        for snap in snapshots:
            table.add_row(
                snap["id"],
                snap["name"],
                snap["timestamp"],
                snap.get("checksum", "N/A")[:8] + "...",
            )

        console.print(table)

    except Exception as e:
        console.print(f"[red]Error listing snapshots: {e}[/red]")
        sys.exit(1)


@snapshot.command("diff")
@click.argument("before_id")
@click.argument("after_id")
@click.option("--path", "-p", type=click.Path(exists=True), default=".", help="Exploration path")
@click.option("--output", "-o", type=click.Choice(["text", "json", "markdown"]), default="text")
def snapshot_diff(before_id: str, after_id: str, path: str, output: str):
    """Compare two snapshots and show differences."""
    from blackbox.core.config import load_config
    from blackbox.core.snapshot import SnapshotManager
    from blackbox.core.diff import compute_diff

    exploration_path = _find_exploration_path(path)
    if not exploration_path:
        console.print("[red]Error: No blackbox-exploration directory found[/red]")
        sys.exit(1)

    try:
        config = load_config(exploration_path.parent)
        manager = SnapshotManager(exploration_path, config)

        before = manager.load(before_id)
        after = manager.load(after_id)

        diff = compute_diff(before, after)

        if output == "json":
            console.print(json.dumps(diff.to_dict(), indent=2, default=str))
        elif output == "markdown":
            console.print(diff.to_markdown())
        else:
            # Text output
            console.print(f"\n[bold]Diff: {before_id} → {after_id}[/bold]\n")
            console.print(f"Total changes: {len(diff.changes)}")
            console.print(f"Tables affected: {', '.join(diff.tables_affected) or 'None'}")
            console.print(f"  Inserts: {len(diff.inserts)}")
            console.print(f"  Updates: {len(diff.updates)}")
            console.print(f"  Deletes: {len(diff.deletes)}")

            if diff.changes:
                console.print("\n[bold]Changes:[/bold]")
                for change in diff.changes[:20]:  # Limit display
                    console.print(f"  [{change.change_type.value}] {change.path}")

                if len(diff.changes) > 20:
                    console.print(f"  ... and {len(diff.changes) - 20} more")

    except Exception as e:
        console.print(f"[red]Error computing diff: {e}[/red]")
        sys.exit(1)


@main.command()
@click.option("--path", "-p", type=click.Path(exists=True), default=".", help="Exploration path")
def status(path: str):
    """Show exploration status and progress."""
    exploration_path = _find_exploration_path(path)
    if not exploration_path:
        console.print("[red]Error: No blackbox-exploration directory found[/red]")
        sys.exit(1)

    # Load coverage
    coverage_path = exploration_path / ".blackbox" / "coverage.json"
    if coverage_path.exists():
        with open(coverage_path) as f:
            coverage = json.load(f)
    else:
        coverage = {}

    # Load config
    config_path = exploration_path / ".blackbox" / "config.yaml"
    if config_path.exists():
        from blackbox.core.config import load_config

        config = load_config(config_path)
        target_name = config.target.name
    else:
        target_name = "Unknown"

    # Build status display
    panel = Panel(
        f"""[bold]Target:[/bold] {target_name}
[bold]Path:[/bold] {exploration_path}

[bold]Coverage:[/bold]
  Tables analyzed: {len(coverage.get('tables_analyzed', []))}
  Operations mapped: {len(coverage.get('operations_mapped', []))}
  State machines: {len(coverage.get('state_machines_extracted', []))}
  Formulas extracted: {len(coverage.get('formulas_extracted', []))}
  Unknowns resolved: {len(coverage.get('unknowns_resolved', []))}
""",
        title="[bold blue]Black Box Exploration Status[/bold blue]",
        border_style="blue",
    )

    console.print(panel)

    # Show directory tree
    tree = Tree(f"[bold]{exploration_path.name}[/bold]")
    for item in sorted(exploration_path.iterdir()):
        if item.is_dir() and not item.name.startswith("."):
            branch = tree.add(f"[blue]{item.name}/[/blue]")
            file_count = len(list(item.rglob("*")))
            if file_count > 0:
                branch.add(f"[dim]{file_count} files[/dim]")

    console.print("\n[bold]Directory Structure:[/bold]")
    console.print(tree)


@main.command()
@click.option("--path", "-p", type=click.Path(exists=True), default=".", help="Exploration path")
@click.option("--snapshot-id", "-s", help="Snapshot ID to reset to (default: baseline)")
def reset(path: str, snapshot_id: Optional[str]):
    """Reset sandbox to a known state."""
    from blackbox.core.reset import reset_sandbox

    exploration_path = _find_exploration_path(path)
    if not exploration_path:
        console.print("[red]Error: No blackbox-exploration directory found[/red]")
        sys.exit(1)

    console.print("[blue]Resetting sandbox...[/blue]")

    try:
        result = reset_sandbox(exploration_path, snapshot_id)

        if result.success:
            console.print(f"[green]✓ {result.message}[/green]")
            console.print(f"  Duration: {result.duration_seconds:.2f}s")
        else:
            console.print(f"[red]✗ {result.message}[/red]")
            sys.exit(1)

    except Exception as e:
        console.print(f"[red]Error resetting sandbox: {e}[/red]")
        sys.exit(1)


@main.command()
@click.option("--path", "-p", type=click.Path(exists=True), default=".", help="Exploration path")
def schema(path: str):
    """Extract and display database schema."""
    from blackbox.core.config import load_config
    from blackbox.adapters import get_adapter

    exploration_path = _find_exploration_path(path)
    if not exploration_path:
        console.print("[red]Error: No blackbox-exploration directory found[/red]")
        sys.exit(1)

    try:
        config = load_config(exploration_path.parent)
        adapter = get_adapter(config)

        schema = adapter.get_schema()

        console.print(f"\n[bold blue]Database Schema[/bold blue] ({len(schema)} tables)\n")

        for table_name, table_info in sorted(schema.items()):
            console.print(f"[bold green]{table_name}[/bold green] ({table_info.row_count} rows)")

            for col in table_info.columns:
                pk = "[yellow]PK[/yellow] " if col.is_primary_key else ""
                fk = "[cyan]FK[/cyan] " if col.is_foreign_key else ""
                nullable = "" if col.nullable else "[red]*[/red]"
                console.print(f"  {pk}{fk}{col.name}: {col.data_type}{nullable}")

            if table_info.foreign_keys:
                console.print("  [dim]Foreign Keys:[/dim]")
                for fk in table_info.foreign_keys:
                    console.print(
                        f"    [dim]{fk.columns} → {fk.referenced_table}.{fk.referenced_columns}[/dim]"
                    )

            console.print()

    except Exception as e:
        console.print(f"[red]Error extracting schema: {e}[/red]")
        sys.exit(1)


def _find_exploration_path(start_path: str) -> Optional[Path]:
    """Find the blackbox-exploration directory."""
    path = Path(start_path).resolve()

    # Check if start_path is already the exploration directory
    if path.name == "blackbox-exploration" and path.is_dir():
        return path

    # Check for exploration directory inside start_path
    exploration = path / "blackbox-exploration"
    if exploration.is_dir():
        return exploration

    # Walk up to find exploration directory
    for parent in path.parents:
        exploration = parent / "blackbox-exploration"
        if exploration.is_dir():
            return exploration

    return None


if __name__ == "__main__":
    main()
