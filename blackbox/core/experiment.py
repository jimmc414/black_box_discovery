"""
Experiment logging and management for Black Box Discovery.

Experiments are the fundamental unit of discovery - each experiment
documents a hypothesis, action, observation, and conclusion.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from pathlib import Path
from typing import Any, Optional


class ExperimentStatus(Enum):
    """Status of an experiment."""

    PLANNED = "planned"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"
    INCONCLUSIVE = "inconclusive"


@dataclass
class Experiment:
    """
    Represents a single exploration experiment.

    An experiment follows the scientific method:
    1. Hypothesis: What we expect to happen
    2. Setup: Preconditions and initial state
    3. Action: The operation performed
    4. Observation: What actually happened (diff)
    5. Conclusion: What we learned

    Attributes:
        id: Unique identifier
        operation: Name of the operation being investigated
        variant: Description of this specific test case
        hypothesis: What we expect to observe
        preconditions: Required setup before action
        action: Description of the action taken
        snapshot_before: ID of pre-action snapshot
        snapshot_after: ID of post-action snapshot
        observations: What was observed (including diff summary)
        conclusions: What we learned
        new_questions: Questions raised by this experiment
        follow_ups: Suggested follow-up experiments
        status: Current status of the experiment
        timestamp: When the experiment was conducted
        metadata: Additional context
    """

    id: str
    operation: str
    variant: str
    hypothesis: str = ""
    preconditions: list[str] = field(default_factory=list)
    action: str = ""
    snapshot_before: str = ""
    snapshot_after: str = ""
    observations: dict[str, Any] = field(default_factory=dict)
    conclusions: list[str] = field(default_factory=list)
    new_questions: list[str] = field(default_factory=list)
    follow_ups: list[str] = field(default_factory=list)
    status: ExperimentStatus = ExperimentStatus.PLANNED
    timestamp: datetime = field(default_factory=datetime.now)
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        """Convert to dictionary for serialization."""
        return {
            "id": self.id,
            "operation": self.operation,
            "variant": self.variant,
            "hypothesis": self.hypothesis,
            "preconditions": self.preconditions,
            "action": self.action,
            "snapshot_before": self.snapshot_before,
            "snapshot_after": self.snapshot_after,
            "observations": self.observations,
            "conclusions": self.conclusions,
            "new_questions": self.new_questions,
            "follow_ups": self.follow_ups,
            "status": self.status.value,
            "timestamp": self.timestamp.isoformat(),
            "metadata": self.metadata,
        }

    @classmethod
    def from_dict(cls, d: dict[str, Any]) -> Experiment:
        """Create from dictionary."""
        return cls(
            id=d["id"],
            operation=d["operation"],
            variant=d["variant"],
            hypothesis=d.get("hypothesis", ""),
            preconditions=d.get("preconditions", []),
            action=d.get("action", ""),
            snapshot_before=d.get("snapshot_before", ""),
            snapshot_after=d.get("snapshot_after", ""),
            observations=d.get("observations", {}),
            conclusions=d.get("conclusions", []),
            new_questions=d.get("new_questions", []),
            follow_ups=d.get("follow_ups", []),
            status=ExperimentStatus(d.get("status", "planned")),
            timestamp=datetime.fromisoformat(d["timestamp"])
            if "timestamp" in d
            else datetime.now(),
            metadata=d.get("metadata", {}),
        )

    def to_markdown(self) -> str:
        """Generate markdown documentation of the experiment."""
        lines = [
            f"# Experiment: {self.id}",
            "",
            f"**Operation:** {self.operation}",
            f"**Variant:** {self.variant}",
            f"**Status:** {self.status.value}",
            f"**Timestamp:** {self.timestamp.isoformat()}",
            "",
            "## Hypothesis",
            "",
            self.hypothesis or "_No hypothesis specified_",
            "",
            "## Preconditions",
            "",
        ]

        if self.preconditions:
            for pre in self.preconditions:
                lines.append(f"- {pre}")
        else:
            lines.append("_No preconditions specified_")

        lines.extend(
            [
                "",
                "## Action",
                "",
                self.action or "_No action specified_",
                "",
                "## Snapshots",
                "",
                f"- **Before:** `{self.snapshot_before or 'N/A'}`",
                f"- **After:** `{self.snapshot_after or 'N/A'}`",
                "",
                "## Observations",
                "",
            ]
        )

        if self.observations:
            lines.append("```json")
            lines.append(json.dumps(self.observations, indent=2, default=str))
            lines.append("```")
        else:
            lines.append("_No observations recorded_")

        lines.extend(
            [
                "",
                "## Conclusions",
                "",
            ]
        )

        if self.conclusions:
            for conclusion in self.conclusions:
                lines.append(f"- {conclusion}")
        else:
            lines.append("_No conclusions yet_")

        if self.new_questions:
            lines.extend(
                [
                    "",
                    "## New Questions",
                    "",
                ]
            )
            for question in self.new_questions:
                lines.append(f"- {question}")

        if self.follow_ups:
            lines.extend(
                [
                    "",
                    "## Follow-up Experiments",
                    "",
                ]
            )
            for followup in self.follow_ups:
                lines.append(f"- {followup}")

        return "\n".join(lines)


class ExperimentLog:
    """
    Manages the experiment log for an exploration.

    Provides CRUD operations and querying for experiments.
    """

    def __init__(self, exploration_path: Path):
        """
        Initialize experiment log.

        Args:
            exploration_path: Path to blackbox-exploration directory
        """
        self.exploration_path = Path(exploration_path)
        self.experiments_dir = self.exploration_path / "experiments"
        self.experiments_dir.mkdir(parents=True, exist_ok=True)
        self.log_file = self.experiments_dir / "log.jsonl"
        self.index_file = self.experiments_dir / "index.json"

    def create(
        self,
        operation: str,
        variant: str,
        hypothesis: str = "",
        **kwargs,
    ) -> Experiment:
        """
        Create a new experiment.

        Args:
            operation: Name of the operation being investigated
            variant: Description of this specific test case
            hypothesis: What we expect to observe
            **kwargs: Additional experiment fields

        Returns:
            The created Experiment
        """
        timestamp = datetime.now()
        exp_id = f"{timestamp.strftime('%Y%m%d_%H%M%S')}_{operation}_{variant}".replace(" ", "_")

        experiment = Experiment(
            id=exp_id,
            operation=operation,
            variant=variant,
            hypothesis=hypothesis,
            timestamp=timestamp,
            **kwargs,
        )

        self._append_to_log(experiment)
        self._update_index(experiment)

        return experiment

    def update(self, experiment: Experiment) -> None:
        """
        Update an existing experiment.

        Args:
            experiment: The experiment to update
        """
        # Save updated markdown
        md_path = self.experiments_dir / f"{experiment.id}.md"
        with open(md_path, "w") as f:
            f.write(experiment.to_markdown())

        # Append update to log
        self._append_to_log(experiment)
        self._update_index(experiment)

    def get(self, experiment_id: str) -> Optional[Experiment]:
        """
        Get an experiment by ID.

        Args:
            experiment_id: The experiment ID

        Returns:
            The Experiment or None if not found
        """
        # Check index first
        index = self._load_index()
        if experiment_id not in index:
            return None

        # Load from log (get latest version)
        experiments = self._load_log()
        for exp in reversed(experiments):
            if exp.id == experiment_id:
                return exp

        return None

    def list(
        self,
        operation: Optional[str] = None,
        status: Optional[ExperimentStatus] = None,
        limit: int = 100,
    ) -> list[Experiment]:
        """
        List experiments with optional filtering.

        Args:
            operation: Filter by operation name
            status: Filter by status
            limit: Maximum number to return

        Returns:
            List of matching experiments
        """
        experiments = self._load_log()

        if operation:
            experiments = [e for e in experiments if e.operation == operation]
        if status:
            experiments = [e for e in experiments if e.status == status]

        # Return most recent first
        return sorted(experiments, key=lambda e: e.timestamp, reverse=True)[:limit]

    def list_operations(self) -> list[str]:
        """Get list of all operations that have experiments."""
        index = self._load_index()
        operations = set()
        for exp_data in index.values():
            operations.add(exp_data.get("operation", ""))
        return sorted(operations)

    def _append_to_log(self, experiment: Experiment) -> None:
        """Append experiment to the JSONL log."""
        with open(self.log_file, "a") as f:
            f.write(json.dumps(experiment.to_dict(), default=str) + "\n")

    def _load_log(self) -> list[Experiment]:
        """Load all experiments from the log."""
        if not self.log_file.exists():
            return []

        experiments = []
        with open(self.log_file, "r") as f:
            for line in f:
                if line.strip():
                    experiments.append(Experiment.from_dict(json.loads(line)))

        return experiments

    def _update_index(self, experiment: Experiment) -> None:
        """Update the experiment index."""
        index = self._load_index()
        index[experiment.id] = {
            "operation": experiment.operation,
            "variant": experiment.variant,
            "status": experiment.status.value,
            "timestamp": experiment.timestamp.isoformat(),
        }

        with open(self.index_file, "w") as f:
            json.dump(index, f, indent=2)

    def _load_index(self) -> dict[str, Any]:
        """Load the experiment index."""
        if not self.index_file.exists():
            return {}

        with open(self.index_file, "r") as f:
            return json.load(f)

    def get_stats(self) -> dict[str, Any]:
        """Get statistics about the experiment log."""
        index = self._load_index()

        stats = {
            "total_experiments": len(index),
            "by_status": {},
            "by_operation": {},
            "recent": [],
        }

        for exp_id, exp_data in index.items():
            status = exp_data.get("status", "unknown")
            operation = exp_data.get("operation", "unknown")

            stats["by_status"][status] = stats["by_status"].get(status, 0) + 1
            stats["by_operation"][operation] = stats["by_operation"].get(operation, 0) + 1

        # Get 5 most recent
        sorted_exps = sorted(index.items(), key=lambda x: x[1].get("timestamp", ""), reverse=True)
        stats["recent"] = [
            {"id": exp_id, **exp_data} for exp_id, exp_data in sorted_exps[:5]
        ]

        return stats
