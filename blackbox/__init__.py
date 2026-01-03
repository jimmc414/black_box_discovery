"""
Black Box Discovery Framework

A comprehensive framework for reverse-engineering legacy systems through
systematic experimentation and behavioral mapping.

Core Methodology: SAD (Snapshot-Action-Diff)
1. Snapshot: Capture system state before operation
2. Action: Execute the operation under investigation
3. Diff: Compare before/after states to map behavior

Usage:
    from blackbox import BlackBoxExplorer

    explorer = BlackBoxExplorer("path/to/target")
    explorer.init()

    # Capture baseline
    baseline = explorer.snapshot("baseline")

    # Execute operation and capture
    explorer.execute_operation("create_invoice", {...})
    after = explorer.snapshot("after_create")

    # Analyze changes
    diff = explorer.diff(baseline, after)
    explorer.log_experiment("create_invoice", diff)
"""

__version__ = "0.1.0"
__author__ = "Jim"

from blackbox.core.config import Config, load_config
from blackbox.core.snapshot import Snapshot, capture_snapshot
from blackbox.core.diff import Diff, compute_diff
from blackbox.core.experiment import Experiment, ExperimentLog

__all__ = [
    "__version__",
    "Config",
    "load_config",
    "Snapshot",
    "capture_snapshot",
    "Diff",
    "compute_diff",
    "Experiment",
    "ExperimentLog",
]
