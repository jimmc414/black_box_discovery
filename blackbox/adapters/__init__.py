"""
Database and system adapters for Black Box Discovery.

Adapters provide a unified interface for capturing state from
different types of systems (SQLite, PostgreSQL, filesystem, etc.).
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from blackbox.adapters.base import BaseAdapter

if TYPE_CHECKING:
    from blackbox.core.config import Config

__all__ = [
    "BaseAdapter",
    "get_adapter",
]


def get_adapter(config: "Config") -> BaseAdapter:
    """
    Get the appropriate adapter based on configuration.

    Args:
        config: Exploration configuration

    Returns:
        Configured adapter instance

    Raises:
        ValueError: If no suitable adapter found
    """
    if config.database is None:
        raise ValueError("No database configured")

    db_type = config.database.type

    if db_type == "sqlite":
        from blackbox.adapters.sqlite import SQLiteAdapter
        return SQLiteAdapter(config)
    elif db_type == "postgres":
        from blackbox.adapters.postgres import PostgresAdapter
        return PostgresAdapter(config)
    elif db_type == "mysql":
        from blackbox.adapters.mysql import MySQLAdapter
        return MySQLAdapter(config)
    else:
        raise ValueError(f"Unknown database type: {db_type}")
