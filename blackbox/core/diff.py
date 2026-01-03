"""
Diff computation for Black Box Discovery.

Computes and represents differences between snapshots,
enabling precise identification of system behavior.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Optional

from deepdiff import DeepDiff

from blackbox.core.snapshot import Snapshot


class ChangeType(Enum):
    """Types of changes detected in a diff."""

    INSERT = "insert"
    DELETE = "delete"
    UPDATE = "update"
    TYPE_CHANGE = "type_change"


@dataclass
class Change:
    """
    Represents a single change between snapshots.

    Attributes:
        path: JSON path to the changed element (e.g., "users.0.name")
        change_type: Type of change (insert, delete, update)
        old_value: Value before change (None for inserts)
        new_value: Value after change (None for deletes)
        table: Table name if applicable
        column: Column name if applicable
    """

    path: str
    change_type: ChangeType
    old_value: Any = None
    new_value: Any = None
    table: Optional[str] = None
    column: Optional[str] = None

    def to_dict(self) -> dict[str, Any]:
        """Convert to dictionary for serialization."""
        return {
            "path": self.path,
            "change_type": self.change_type.value,
            "old_value": self.old_value,
            "new_value": self.new_value,
            "table": self.table,
            "column": self.column,
        }


@dataclass
class Diff:
    """
    Represents the complete difference between two snapshots.

    Attributes:
        before_id: ID of the 'before' snapshot
        after_id: ID of the 'after' snapshot
        timestamp: When the diff was computed
        changes: List of individual changes
        summary: Aggregated summary by table/entity
        raw_diff: The underlying DeepDiff object for advanced queries
    """

    before_id: str
    after_id: str
    timestamp: datetime
    changes: list[Change] = field(default_factory=list)
    summary: dict[str, Any] = field(default_factory=dict)
    raw_diff: Optional[dict] = None

    @property
    def has_changes(self) -> bool:
        """Check if any changes were detected."""
        return len(self.changes) > 0

    @property
    def tables_affected(self) -> set[str]:
        """Get set of all tables affected by changes."""
        return {c.table for c in self.changes if c.table}

    @property
    def inserts(self) -> list[Change]:
        """Get all insert changes."""
        return [c for c in self.changes if c.change_type == ChangeType.INSERT]

    @property
    def updates(self) -> list[Change]:
        """Get all update changes."""
        return [c for c in self.changes if c.change_type == ChangeType.UPDATE]

    @property
    def deletes(self) -> list[Change]:
        """Get all delete changes."""
        return [c for c in self.changes if c.change_type == ChangeType.DELETE]

    def changes_for_table(self, table: str) -> list[Change]:
        """Get all changes for a specific table."""
        return [c for c in self.changes if c.table == table]

    def to_dict(self) -> dict[str, Any]:
        """Convert to dictionary for serialization."""
        return {
            "before_id": self.before_id,
            "after_id": self.after_id,
            "timestamp": self.timestamp.isoformat(),
            "changes": [c.to_dict() for c in self.changes],
            "summary": self.summary,
        }

    def to_markdown(self) -> str:
        """Generate a markdown representation of the diff."""
        lines = [
            f"# Diff: {self.before_id} → {self.after_id}",
            f"",
            f"**Computed:** {self.timestamp.isoformat()}",
            f"**Total Changes:** {len(self.changes)}",
            f"**Tables Affected:** {', '.join(self.tables_affected) or 'None'}",
            "",
            "## Summary",
            "",
            f"- Inserts: {len(self.inserts)}",
            f"- Updates: {len(self.updates)}",
            f"- Deletes: {len(self.deletes)}",
            "",
        ]

        if self.tables_affected:
            lines.extend(["## Changes by Table", ""])
            for table in sorted(self.tables_affected):
                table_changes = self.changes_for_table(table)
                lines.append(f"### {table} ({len(table_changes)} changes)")
                lines.append("")
                for change in table_changes[:10]:  # Limit to first 10 per table
                    if change.change_type == ChangeType.INSERT:
                        lines.append(f"- **INSERT:** `{change.path}`")
                        lines.append(f"  - Value: `{_truncate(change.new_value)}`")
                    elif change.change_type == ChangeType.DELETE:
                        lines.append(f"- **DELETE:** `{change.path}`")
                        lines.append(f"  - Was: `{_truncate(change.old_value)}`")
                    elif change.change_type == ChangeType.UPDATE:
                        lines.append(f"- **UPDATE:** `{change.path}`")
                        lines.append(
                            f"  - `{_truncate(change.old_value)}` → `{_truncate(change.new_value)}`"
                        )
                if len(table_changes) > 10:
                    lines.append(f"  - ... and {len(table_changes) - 10} more changes")
                lines.append("")

        return "\n".join(lines)


def _truncate(value: Any, max_length: int = 50) -> str:
    """Truncate a value for display."""
    s = str(value)
    if len(s) > max_length:
        return s[: max_length - 3] + "..."
    return s


def _parse_path(path: str) -> tuple[Optional[str], Optional[str]]:
    """
    Parse a DeepDiff path to extract table and column names.

    Args:
        path: DeepDiff path string like "root['users'][0]['name']"

    Returns:
        Tuple of (table_name, column_name) or (None, None)
    """
    # Extract components from path like "root['users'][0]['name']"
    import re

    parts = re.findall(r"\['([^']+)'\]", path)
    if len(parts) >= 1:
        table = parts[0]
        column = parts[-1] if len(parts) > 1 else None
        return table, column
    return None, None


def compute_diff(
    before: Snapshot,
    after: Snapshot,
    ignore_paths: Optional[list[str]] = None,
    significant_only: bool = False,
) -> Diff:
    """
    Compute the difference between two snapshots.

    Args:
        before: The 'before' snapshot
        after: The 'after' snapshot
        ignore_paths: List of paths to ignore (e.g., ['updated_at', 'id'])
        significant_only: If True, filter out trivial changes

    Returns:
        Diff object containing all detected changes
    """
    # Default paths to ignore (auto-generated, non-deterministic values)
    default_ignore = [
        "created_at",
        "updated_at",
        "modified_at",
        "timestamp",
        "last_modified",
    ]

    exclude_regex = []
    for path in (ignore_paths or []) + default_ignore:
        # Convert to regex patterns for DeepDiff
        exclude_regex.append(rf".*\['{path}'\]$")

    # Compute deep diff
    deep_diff = DeepDiff(
        before.data,
        after.data,
        exclude_regex_paths=exclude_regex if exclude_regex else None,
        ignore_order=True,
        report_repetition=True,
        verbose_level=2,
    )

    # Convert DeepDiff results to our Change objects
    changes = []

    # Handle additions
    for path, value in deep_diff.get("dictionary_item_added", {}).items():
        table, column = _parse_path(path)
        changes.append(
            Change(
                path=path,
                change_type=ChangeType.INSERT,
                new_value=value,
                table=table,
                column=column,
            )
        )

    for path, value in deep_diff.get("iterable_item_added", {}).items():
        table, column = _parse_path(path)
        changes.append(
            Change(
                path=path,
                change_type=ChangeType.INSERT,
                new_value=value,
                table=table,
                column=column,
            )
        )

    # Handle deletions
    for path, value in deep_diff.get("dictionary_item_removed", {}).items():
        table, column = _parse_path(path)
        changes.append(
            Change(
                path=path,
                change_type=ChangeType.DELETE,
                old_value=value,
                table=table,
                column=column,
            )
        )

    for path, value in deep_diff.get("iterable_item_removed", {}).items():
        table, column = _parse_path(path)
        changes.append(
            Change(
                path=path,
                change_type=ChangeType.DELETE,
                old_value=value,
                table=table,
                column=column,
            )
        )

    # Handle updates
    for path, change_dict in deep_diff.get("values_changed", {}).items():
        table, column = _parse_path(path)
        changes.append(
            Change(
                path=path,
                change_type=ChangeType.UPDATE,
                old_value=change_dict.get("old_value"),
                new_value=change_dict.get("new_value"),
                table=table,
                column=column,
            )
        )

    # Handle type changes
    for path, change_dict in deep_diff.get("type_changes", {}).items():
        table, column = _parse_path(path)
        changes.append(
            Change(
                path=path,
                change_type=ChangeType.TYPE_CHANGE,
                old_value=change_dict.get("old_value"),
                new_value=change_dict.get("new_value"),
                table=table,
                column=column,
            )
        )

    # Build summary
    summary = {
        "total_changes": len(changes),
        "inserts": len([c for c in changes if c.change_type == ChangeType.INSERT]),
        "updates": len([c for c in changes if c.change_type == ChangeType.UPDATE]),
        "deletes": len([c for c in changes if c.change_type == ChangeType.DELETE]),
        "tables_affected": list({c.table for c in changes if c.table}),
    }

    return Diff(
        before_id=before.id,
        after_id=after.id,
        timestamp=datetime.now(),
        changes=changes,
        summary=summary,
        raw_diff=dict(deep_diff) if deep_diff else None,
    )
