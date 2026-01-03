"""
SQLite adapter for Black Box Discovery.

Provides state capture and restoration for SQLite databases.
"""

from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Any, Optional

from blackbox.adapters.base import (
    BaseAdapter,
    ColumnInfo,
    ConstraintInfo,
    ForeignKeyInfo,
    IndexInfo,
    TableInfo,
    TriggerInfo,
)
from blackbox.core.config import Config


class SQLiteAdapter(BaseAdapter):
    """
    Adapter for SQLite databases.

    Handles state capture, restoration, and schema extraction
    for SQLite database files.
    """

    def __init__(self, config: Config):
        """
        Initialize SQLite adapter.

        Args:
            config: Exploration configuration with database.connection
                   pointing to the SQLite database file
        """
        super().__init__(config)

        if not config.database:
            raise ValueError("No database configuration provided")

        self.db_path = Path(config.database.connection)
        self._connection: Optional[sqlite3.Connection] = None

    @property
    def connection(self) -> sqlite3.Connection:
        """Get or create database connection."""
        if self._connection is None:
            self._connection = sqlite3.connect(str(self.db_path))
            self._connection.row_factory = sqlite3.Row
        return self._connection

    def close(self) -> None:
        """Close the database connection."""
        if self._connection:
            self._connection.close()
            self._connection = None

    def capture_state(self) -> dict[str, Any]:
        """
        Capture complete database state.

        Returns:
            Dictionary with table names as keys and list of row dicts as values
        """
        state = {}
        tables = self.get_table_names()

        for table in tables:
            # Skip SQLite internal tables
            if table.startswith("sqlite_"):
                continue

            state[table] = self.get_table_data(table)

        return state

    def restore_state(self, state: dict[str, Any]) -> None:
        """
        Restore database to a captured state.

        WARNING: This will delete all existing data and replace it.

        Args:
            state: State dictionary from capture_state()
        """
        cursor = self.connection.cursor()

        try:
            # Disable foreign key checks during restore
            cursor.execute("PRAGMA foreign_keys = OFF")

            for table, rows in state.items():
                # Clear existing data
                cursor.execute(f"DELETE FROM {table}")

                if not rows:
                    continue

                # Insert all rows
                columns = list(rows[0].keys())
                placeholders = ", ".join(["?" for _ in columns])
                column_names = ", ".join([f'"{c}"' for c in columns])

                insert_sql = f"INSERT INTO {table} ({column_names}) VALUES ({placeholders})"

                for row in rows:
                    values = [row.get(col) for col in columns]
                    cursor.execute(insert_sql, values)

            # Re-enable foreign key checks
            cursor.execute("PRAGMA foreign_keys = ON")

            self.connection.commit()

        except Exception:
            self.connection.rollback()
            raise

    def get_schema(self) -> dict[str, TableInfo]:
        """
        Extract complete database schema.

        Returns:
            Dictionary mapping table names to TableInfo objects
        """
        schema = {}
        cursor = self.connection.cursor()

        # Get all tables
        cursor.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'"
        )
        tables = [row[0] for row in cursor.fetchall()]

        for table in tables:
            schema[table] = self._get_table_info(table)

        return schema

    def _get_table_info(self, table: str) -> TableInfo:
        """Get detailed information about a table."""
        cursor = self.connection.cursor()

        # Get column info using PRAGMA
        cursor.execute(f"PRAGMA table_info({table})")
        columns_raw = cursor.fetchall()

        columns = []
        primary_keys = []

        for col in columns_raw:
            col_info = ColumnInfo(
                name=col[1],
                data_type=col[2] or "TEXT",
                nullable=not bool(col[3]),
                default=col[4],
                is_primary_key=bool(col[5]),
                is_foreign_key=False,  # Will be updated below
            )
            columns.append(col_info)
            if col[5]:  # pk column
                primary_keys.append(col[1])

        # Get foreign keys
        cursor.execute(f"PRAGMA foreign_key_list({table})")
        fk_raw = cursor.fetchall()

        foreign_keys = []
        fk_columns = set()

        for fk in fk_raw:
            fk_info = ForeignKeyInfo(
                name=f"fk_{table}_{fk[2]}",
                columns=[fk[3]],
                referenced_table=fk[2],
                referenced_columns=[fk[4]],
                on_delete=fk[6] if len(fk) > 6 else None,
                on_update=fk[5] if len(fk) > 5 else None,
            )
            foreign_keys.append(fk_info)
            fk_columns.add(fk[3])

        # Update is_foreign_key for columns
        for col in columns:
            if col.name in fk_columns:
                col.is_foreign_key = True

        # Get indexes
        cursor.execute(f"PRAGMA index_list({table})")
        idx_raw = cursor.fetchall()

        indexes = []
        for idx in idx_raw:
            cursor.execute(f"PRAGMA index_info({idx[1]})")
            idx_cols = [row[2] for row in cursor.fetchall()]

            indexes.append(
                IndexInfo(
                    name=idx[1],
                    columns=idx_cols,
                    is_unique=bool(idx[2]),
                    is_primary=idx[1].startswith("sqlite_autoindex"),
                )
            )

        # Get row count
        cursor.execute(f"SELECT COUNT(*) FROM {table}")
        row_count = cursor.fetchone()[0]

        # Check for constraints in table SQL
        cursor.execute(
            "SELECT sql FROM sqlite_master WHERE type='table' AND name=?",
            (table,),
        )
        table_sql = cursor.fetchone()
        constraints = self._parse_constraints(table_sql[0] if table_sql else "")

        return TableInfo(
            name=table,
            schema=None,  # SQLite doesn't have schemas
            columns=columns,
            row_count=row_count,
            primary_key=primary_keys,
            foreign_keys=foreign_keys,
            indexes=indexes,
            constraints=constraints,
        )

    def _parse_constraints(self, table_sql: str) -> list[ConstraintInfo]:
        """Parse CHECK constraints from table SQL."""
        constraints = []

        # Simple parsing for CHECK constraints
        import re

        check_pattern = r"CHECK\s*\(([^)]+)\)"
        for match in re.finditer(check_pattern, table_sql, re.IGNORECASE):
            constraints.append(
                ConstraintInfo(
                    name=f"check_{len(constraints)}",
                    type="CHECK",
                    definition=match.group(1),
                )
            )

        return constraints

    def get_table_data(self, table: str, limit: Optional[int] = None) -> list[dict[str, Any]]:
        """
        Get all data from a table.

        Args:
            table: Table name
            limit: Optional row limit

        Returns:
            List of row dictionaries
        """
        cursor = self.connection.cursor()

        query = f"SELECT * FROM {table}"
        if limit:
            query += f" LIMIT {limit}"

        cursor.execute(query)
        columns = [description[0] for description in cursor.description]
        rows = cursor.fetchall()

        return [dict(zip(columns, row)) for row in rows]

    def execute_query(self, query: str, params: Optional[dict] = None) -> list[dict[str, Any]]:
        """
        Execute a read-only query.

        Args:
            query: SQL query
            params: Optional named parameters

        Returns:
            List of result row dictionaries
        """
        cursor = self.connection.cursor()

        if params:
            cursor.execute(query, params)
        else:
            cursor.execute(query)

        if cursor.description:
            columns = [description[0] for description in cursor.description]
            rows = cursor.fetchall()
            return [dict(zip(columns, row)) for row in rows]

        return []

    def get_triggers(self) -> list[TriggerInfo]:
        """
        Get all triggers defined in the database.

        Returns:
            List of TriggerInfo objects
        """
        cursor = self.connection.cursor()

        cursor.execute(
            "SELECT name, tbl_name, sql FROM sqlite_master WHERE type='trigger'"
        )
        triggers = []

        for row in cursor.fetchall():
            name, table, sql = row

            # Parse timing and event from SQL
            timing = "AFTER"
            event = "INSERT"

            if sql:
                sql_upper = sql.upper()
                if "BEFORE" in sql_upper:
                    timing = "BEFORE"
                elif "INSTEAD OF" in sql_upper:
                    timing = "INSTEAD OF"

                if "UPDATE" in sql_upper:
                    event = "UPDATE"
                elif "DELETE" in sql_upper:
                    event = "DELETE"

            triggers.append(
                TriggerInfo(
                    name=name,
                    table=table,
                    event=event,
                    timing=timing,
                    definition=sql or "",
                )
            )

        return triggers

    def get_distinct_values(self, table: str, column: str) -> list[Any]:
        """
        Get distinct values for a column (useful for enum detection).

        Args:
            table: Table name
            column: Column name

        Returns:
            List of distinct values
        """
        cursor = self.connection.cursor()
        cursor.execute(f'SELECT DISTINCT "{column}" FROM {table}')
        return [row[0] for row in cursor.fetchall()]

    def get_column_stats(self, table: str, column: str) -> dict[str, Any]:
        """
        Get statistics for a column.

        Args:
            table: Table name
            column: Column name

        Returns:
            Dictionary with min, max, count, null_count, distinct_count
        """
        cursor = self.connection.cursor()

        cursor.execute(
            f"""
            SELECT
                MIN("{column}") as min_val,
                MAX("{column}") as max_val,
                COUNT(*) as total_count,
                SUM(CASE WHEN "{column}" IS NULL THEN 1 ELSE 0 END) as null_count,
                COUNT(DISTINCT "{column}") as distinct_count
            FROM {table}
            """
        )

        row = cursor.fetchone()
        return {
            "min": row[0],
            "max": row[1],
            "count": row[2],
            "null_count": row[3],
            "distinct_count": row[4],
        }
