"""
Sandbox reset utilities for Black Box Discovery.

Provides mechanisms to reset the sandbox environment to a known state,
enabling reproducible experimentation.
"""

from __future__ import annotations

import shutil
import subprocess
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any, Optional

from blackbox.core.config import Config
from blackbox.core.snapshot import Snapshot


@dataclass
class ResetResult:
    """Result of a reset operation."""

    success: bool
    strategy: str
    snapshot_id: Optional[str]
    timestamp: datetime
    duration_seconds: float
    message: str
    details: dict[str, Any]


class ResetManager:
    """
    Manages sandbox reset operations.

    Supports multiple reset strategies:
    - database-copy: Restore database from backup
    - docker: Reset Docker container
    - vm: Reset virtual machine
    - custom: Run custom reset command
    """

    def __init__(self, exploration_path: Path, config: Config):
        """
        Initialize reset manager.

        Args:
            exploration_path: Path to blackbox-exploration directory
            config: Exploration configuration
        """
        self.exploration_path = Path(exploration_path)
        self.config = config
        self.backups_dir = self.exploration_path / "infrastructure" / "backups"
        self.backups_dir.mkdir(parents=True, exist_ok=True)

    def reset_to_snapshot(self, snapshot: Snapshot) -> ResetResult:
        """
        Reset the sandbox to a specific snapshot state.

        Args:
            snapshot: The snapshot to restore to

        Returns:
            ResetResult with operation details
        """
        start_time = datetime.now()
        strategy = self.config.sandbox.strategy

        try:
            if strategy == "database-copy":
                result = self._reset_database_copy(snapshot)
            elif strategy == "docker":
                result = self._reset_docker(snapshot)
            elif strategy == "none":
                result = self._reset_none()
            else:
                # Try custom command
                result = self._reset_custom(snapshot)

            duration = (datetime.now() - start_time).total_seconds()

            return ResetResult(
                success=True,
                strategy=strategy,
                snapshot_id=snapshot.id,
                timestamp=start_time,
                duration_seconds=duration,
                message=f"Successfully reset to snapshot {snapshot.id}",
                details=result,
            )

        except Exception as e:
            duration = (datetime.now() - start_time).total_seconds()
            return ResetResult(
                success=False,
                strategy=strategy,
                snapshot_id=snapshot.id,
                timestamp=start_time,
                duration_seconds=duration,
                message=f"Reset failed: {str(e)}",
                details={"error": str(e)},
            )

    def reset_to_baseline(self) -> ResetResult:
        """
        Reset to the baseline snapshot.

        Returns:
            ResetResult with operation details
        """
        from blackbox.core.snapshot import SnapshotManager

        manager = SnapshotManager(self.exploration_path, self.config)
        snapshots = manager.list()

        # Find baseline snapshot
        baseline = None
        for snap in snapshots:
            if snap["name"] == "baseline":
                baseline = manager.load(snap["id"])
                break

        if baseline is None:
            return ResetResult(
                success=False,
                strategy=self.config.sandbox.strategy,
                snapshot_id=None,
                timestamp=datetime.now(),
                duration_seconds=0,
                message="No baseline snapshot found",
                details={},
            )

        return self.reset_to_snapshot(baseline)

    def create_backup(self, name: str = "backup") -> Path:
        """
        Create a backup of the current sandbox state.

        Args:
            name: Name for the backup

        Returns:
            Path to the backup
        """
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_name = f"{timestamp}_{name}"

        if self.config.database and self.config.database.type == "sqlite":
            # Copy SQLite database file
            db_path = Path(self.config.database.connection)
            if db_path.exists():
                backup_path = self.backups_dir / f"{backup_name}.db"
                shutil.copy2(db_path, backup_path)
                return backup_path

        # For other databases, we'd use pg_dump, mysqldump, etc.
        raise NotImplementedError(
            f"Backup not implemented for {self.config.database.type if self.config.database else 'no database'}"
        )

    def _reset_database_copy(self, snapshot: Snapshot) -> dict[str, Any]:
        """Reset by restoring database from backup."""
        if not self.config.database:
            raise ValueError("No database configured")

        if self.config.database.type == "sqlite":
            return self._reset_sqlite(snapshot)
        elif self.config.database.type == "postgres":
            return self._reset_postgres(snapshot)
        else:
            raise NotImplementedError(f"Database reset not implemented for {self.config.database.type}")

    def _reset_sqlite(self, snapshot: Snapshot) -> dict[str, Any]:
        """Reset SQLite database to snapshot state."""
        from blackbox.adapters.sqlite import SQLiteAdapter

        adapter = SQLiteAdapter(self.config)
        adapter.restore_state(snapshot.data)

        return {"method": "state_restore", "tables_restored": list(snapshot.data.keys())}

    def _reset_postgres(self, snapshot: Snapshot) -> dict[str, Any]:
        """Reset PostgreSQL database to snapshot state."""
        # Would use pg_restore or direct SQL
        raise NotImplementedError("PostgreSQL reset not yet implemented")

    def _reset_docker(self, snapshot: Snapshot) -> dict[str, Any]:
        """Reset by restarting Docker container."""
        # Would use docker-py or subprocess
        raise NotImplementedError("Docker reset not yet implemented")

    def _reset_custom(self, snapshot: Snapshot) -> dict[str, Any]:
        """Reset using custom command."""
        if not self.config.sandbox.reset_command:
            raise ValueError("No custom reset command configured")

        result = subprocess.run(
            self.config.sandbox.reset_command,
            shell=True,
            capture_output=True,
            text=True,
        )

        if result.returncode != 0:
            raise RuntimeError(f"Reset command failed: {result.stderr}")

        return {
            "command": self.config.sandbox.reset_command,
            "stdout": result.stdout,
            "stderr": result.stderr,
        }

    def _reset_none(self) -> dict[str, Any]:
        """No-op reset for when no sandbox is configured."""
        return {"message": "No sandbox reset strategy configured"}


def reset_sandbox(
    exploration_path: Path | str,
    snapshot_id: Optional[str] = None,
    config: Optional[Config] = None,
) -> ResetResult:
    """
    Convenience function to reset the sandbox.

    Args:
        exploration_path: Path to blackbox-exploration directory
        snapshot_id: Optional specific snapshot to reset to (defaults to baseline)
        config: Optional config (loaded from path if not provided)

    Returns:
        ResetResult with operation details
    """
    from blackbox.core.config import load_config
    from blackbox.core.snapshot import SnapshotManager

    exploration_path = Path(exploration_path)

    if config is None:
        config = load_config(exploration_path.parent)

    manager = ResetManager(exploration_path, config)

    if snapshot_id:
        snapshot_manager = SnapshotManager(exploration_path, config)
        snapshot = snapshot_manager.load(snapshot_id)
        return manager.reset_to_snapshot(snapshot)
    else:
        return manager.reset_to_baseline()
