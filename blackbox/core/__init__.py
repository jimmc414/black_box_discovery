"""
Core modules for Black Box Discovery.

This package contains the foundational infrastructure:
- config: Configuration management and validation
- snapshot: State capture mechanisms
- diff: State comparison and change detection
- experiment: Experiment logging and tracking
- reset: Sandbox reset utilities
"""

from blackbox.core.config import Config, load_config
from blackbox.core.snapshot import Snapshot, capture_snapshot
from blackbox.core.diff import Diff, compute_diff
from blackbox.core.experiment import Experiment, ExperimentLog

__all__ = [
    "Config",
    "load_config",
    "Snapshot",
    "capture_snapshot",
    "Diff",
    "compute_diff",
    "Experiment",
    "ExperimentLog",
]
