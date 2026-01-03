"""
Snapshot capture and management for Black Box Discovery.

Snapshots capture the complete state of a system at a point in time,
enabling before/after comparison for behavioral mapping.
"""

from __future__ import annotations

import hashlib
import json
import pickle
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any, Optional

from blackbox.core.config import Config


@dataclass
class Snapshot:
    """
    Represents a point-in-time capture of system state.

    Attributes:
        id: Unique identifier for this snapshot
        name: Human-readable name
        timestamp: When the snapshot was captured
        data: The actual state data (structure depends on adapter)
        metadata: Additional context about the snapshot
        checksum: Hash of the data for integrity verification
    """

    id: str
    name: str
    timestamp: datetime
    data: dict[str, Any]
    metadata: dict[str, Any] = field(default_factory=dict)
    checksum: str = ""

    def __post_init__(self):
        """Compute checksum if not provided."""
        if not self.checksum:
            self.checksum = self._compute_checksum()

    def _compute_checksum(self) -> str:
        """Compute SHA256 checksum of snapshot data."""
        data_str = json.dumps(self.data, sort_keys=True, default=str)
        return hashlib.sha256(data_str.encode()).hexdigest()[:16]

    def verify_integrity(self) -> bool:
        """Verify the snapshot data matches its checksum."""
        return self.checksum == self._compute_checksum()

    def to_dict(self) -> dict[str, Any]:
        """Convert snapshot to dictionary for serialization."""
        return {
            "id": self.id,
            "name": self.name,
            "timestamp": self.timestamp.isoformat(),
            "data": self.data,
            "metadata": self.metadata,
            "checksum": self.checksum,
        }

    @classmethod
    def from_dict(cls, d: dict[str, Any]) -> Snapshot:
        """Create snapshot from dictionary."""
        return cls(
            id=d["id"],
            name=d["name"],
            timestamp=datetime.fromisoformat(d["timestamp"]),
            data=d["data"],
            metadata=d.get("metadata", {}),
            checksum=d.get("checksum", ""),
        )

    def save(self, directory: Path, format: str = "json") -> Path:
        """
        Save snapshot to disk.

        Args:
            directory: Directory to save snapshot in
            format: 'json' or 'pickle'

        Returns:
            Path to saved snapshot file
        """
        directory = Path(directory)
        directory.mkdir(parents=True, exist_ok=True)

        if format == "json":
            filepath = directory / f"{self.id}.json"
            with open(filepath, "w") as f:
                json.dump(self.to_dict(), f, indent=2, default=str)
        elif format == "pickle":
            filepath = directory / f"{self.id}.pkl"
            with open(filepath, "wb") as f:
                pickle.dump(self.to_dict(), f)
        else:
            raise ValueError(f"Unknown format: {format}")

        return filepath

    @classmethod
    def load(cls, filepath: Path) -> Snapshot:
        """
        Load snapshot from disk.

        Args:
            filepath: Path to snapshot file

        Returns:
            Loaded Snapshot object
        """
        filepath = Path(filepath)

        if filepath.suffix == ".json":
            with open(filepath, "r") as f:
                data = json.load(f)
        elif filepath.suffix == ".pkl":
            with open(filepath, "rb") as f:
                data = pickle.load(f)
        else:
            raise ValueError(f"Unknown file format: {filepath.suffix}")

        return cls.from_dict(data)


class SnapshotManager:
    """
    Manages snapshot lifecycle for an exploration.

    Handles capturing, storing, loading, and listing snapshots.
    """

    def __init__(self, exploration_path: Path, config: Config):
        """
        Initialize snapshot manager.

        Args:
            exploration_path: Path to blackbox-exploration directory
            config: Exploration configuration
        """
        self.exploration_path = Path(exploration_path)
        self.config = config
        self.snapshots_dir = self.exploration_path / "infrastructure" / "snapshots"
        self.snapshots_dir.mkdir(parents=True, exist_ok=True)
        self._adapter = None

    @property
    def adapter(self):
        """Lazy-load the appropriate adapter based on config."""
        if self._adapter is None:
            self._adapter = self._create_adapter()
        return self._adapter

    def _create_adapter(self):
        """Create the appropriate adapter based on configuration."""
        from blackbox.adapters import get_adapter

        return get_adapter(self.config)

    def capture(self, name: str, metadata: Optional[dict] = None) -> Snapshot:
        """
        Capture a new snapshot of the current system state.

        Args:
            name: Human-readable name for this snapshot
            metadata: Optional additional context

        Returns:
            The captured Snapshot
        """
        timestamp = datetime.now()
        snapshot_id = f"{timestamp.strftime('%Y%m%d_%H%M%S')}_{name}"

        # Capture data using the adapter
        data = self.adapter.capture_state()

        snapshot = Snapshot(
            id=snapshot_id,
            name=name,
            timestamp=timestamp,
            data=data,
            metadata=metadata or {},
        )

        # Save to disk
        format = self.config.exploration.snapshot_format
        snapshot.save(self.snapshots_dir, format)

        return snapshot

    def load(self, snapshot_id: str) -> Snapshot:
        """
        Load a snapshot by ID.

        Args:
            snapshot_id: The snapshot ID to load

        Returns:
            The loaded Snapshot
        """
        format = self.config.exploration.snapshot_format
        ext = ".json" if format == "json" else ".pkl"
        filepath = self.snapshots_dir / f"{snapshot_id}{ext}"

        if not filepath.exists():
            # Try both formats
            for ext in [".json", ".pkl"]:
                filepath = self.snapshots_dir / f"{snapshot_id}{ext}"
                if filepath.exists():
                    break
            else:
                raise FileNotFoundError(f"Snapshot not found: {snapshot_id}")

        return Snapshot.load(filepath)

    def list(self) -> list[dict[str, Any]]:
        """
        List all available snapshots.

        Returns:
            List of snapshot metadata dictionaries
        """
        snapshots = []
        for filepath in self.snapshots_dir.glob("*.json"):
            with open(filepath, "r") as f:
                data = json.load(f)
            snapshots.append(
                {
                    "id": data["id"],
                    "name": data["name"],
                    "timestamp": data["timestamp"],
                    "checksum": data.get("checksum", ""),
                }
            )
        for filepath in self.snapshots_dir.glob("*.pkl"):
            with open(filepath, "rb") as f:
                data = pickle.load(f)
            snapshots.append(
                {
                    "id": data["id"],
                    "name": data["name"],
                    "timestamp": data["timestamp"],
                    "checksum": data.get("checksum", ""),
                }
            )

        return sorted(snapshots, key=lambda x: x["timestamp"], reverse=True)

    def delete(self, snapshot_id: str) -> bool:
        """
        Delete a snapshot.

        Args:
            snapshot_id: The snapshot ID to delete

        Returns:
            True if deleted, False if not found
        """
        for ext in [".json", ".pkl"]:
            filepath = self.snapshots_dir / f"{snapshot_id}{ext}"
            if filepath.exists():
                filepath.unlink()
                return True
        return False


def capture_snapshot(
    exploration_path: Path | str,
    name: str,
    config: Optional[Config] = None,
    metadata: Optional[dict] = None,
) -> Snapshot:
    """
    Convenience function to capture a snapshot.

    Args:
        exploration_path: Path to blackbox-exploration directory
        name: Name for the snapshot
        config: Optional config (loaded from path if not provided)
        metadata: Optional additional context

    Returns:
        The captured Snapshot
    """
    from blackbox.core.config import load_config

    exploration_path = Path(exploration_path)

    if config is None:
        config = load_config(exploration_path.parent)

    manager = SnapshotManager(exploration_path, config)
    return manager.capture(name, metadata)
