"""
Base adapter interface for Black Box Discovery.

All adapters must implement this interface to provide
consistent state capture and restoration across different systems.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Any, Optional

from blackbox.core.config import Config


@dataclass
class TableInfo:
    """Information about a database table."""

    name: str
    schema: Optional[str]
    columns: list[ColumnInfo]
    row_count: int
    primary_key: list[str]
    foreign_keys: list[ForeignKeyInfo]
    indexes: list[IndexInfo]
    constraints: list[ConstraintInfo]


@dataclass
class ColumnInfo:
    """Information about a database column."""

    name: str
    data_type: str
    nullable: bool
    default: Optional[str]
    is_primary_key: bool
    is_foreign_key: bool
    max_length: Optional[int] = None
    precision: Optional[int] = None
    scale: Optional[int] = None


@dataclass
class ForeignKeyInfo:
    """Information about a foreign key relationship."""

    name: str
    columns: list[str]
    referenced_table: str
    referenced_columns: list[str]
    on_delete: Optional[str] = None
    on_update: Optional[str] = None


@dataclass
class IndexInfo:
    """Information about a database index."""

    name: str
    columns: list[str]
    is_unique: bool
    is_primary: bool


@dataclass
class ConstraintInfo:
    """Information about a database constraint."""

    name: str
    type: str  # CHECK, UNIQUE, etc.
    definition: str


@dataclass
class TriggerInfo:
    """Information about a database trigger."""

    name: str
    table: str
    event: str  # INSERT, UPDATE, DELETE
    timing: str  # BEFORE, AFTER, INSTEAD OF
    definition: str


class BaseAdapter(ABC):
    """
    Abstract base class for system adapters.

    Adapters are responsible for:
    1. Capturing system state (database contents, file contents, etc.)
    2. Restoring system state from a captured snapshot
    3. Extracting schema/structure information
    4. Executing operations on the system
    """

    def __init__(self, config: Config):
        """
        Initialize the adapter.

        Args:
            config: Exploration configuration
        """
        self.config = config

    @abstractmethod
    def capture_state(self) -> dict[str, Any]:
        """
        Capture the complete current state of the system.

        Returns:
            Dictionary containing the system state, typically:
            {
                "table_name": [
                    {"column1": "value1", "column2": "value2"},
                    ...
                ],
                ...
            }
        """
        pass

    @abstractmethod
    def restore_state(self, state: dict[str, Any]) -> None:
        """
        Restore the system to a previously captured state.

        Args:
            state: State dictionary from capture_state()
        """
        pass

    @abstractmethod
    def get_schema(self) -> dict[str, TableInfo]:
        """
        Extract the complete schema of the system.

        Returns:
            Dictionary mapping table names to TableInfo objects
        """
        pass

    @abstractmethod
    def get_table_data(self, table: str, limit: Optional[int] = None) -> list[dict[str, Any]]:
        """
        Get data from a specific table.

        Args:
            table: Name of the table
            limit: Optional limit on number of rows

        Returns:
            List of row dictionaries
        """
        pass

    @abstractmethod
    def execute_query(self, query: str, params: Optional[dict] = None) -> list[dict[str, Any]]:
        """
        Execute a read-only query.

        Args:
            query: SQL query string
            params: Optional query parameters

        Returns:
            List of result row dictionaries
        """
        pass

    @abstractmethod
    def get_triggers(self) -> list[TriggerInfo]:
        """
        Get all triggers defined in the database.

        Returns:
            List of TriggerInfo objects
        """
        pass

    def get_table_names(self) -> list[str]:
        """
        Get list of all table names.

        Returns:
            List of table names
        """
        return list(self.get_schema().keys())

    def get_row_counts(self) -> dict[str, int]:
        """
        Get row counts for all tables.

        Returns:
            Dictionary mapping table names to row counts
        """
        schema = self.get_schema()
        return {name: info.row_count for name, info in schema.items()}

    def validate_connection(self) -> bool:
        """
        Validate that the adapter can connect to the system.

        Returns:
            True if connection is valid
        """
        try:
            self.get_table_names()
            return True
        except Exception:
            return False
