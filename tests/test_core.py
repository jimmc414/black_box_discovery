"""Tests for core functionality."""

import json
import sqlite3
import tempfile
from datetime import datetime
from pathlib import Path

import pytest

from blackbox.core.config import Config, create_default_config, load_config, save_config
from blackbox.core.snapshot import Snapshot, SnapshotManager
from blackbox.core.diff import compute_diff, ChangeType
from blackbox.core.experiment import Experiment, ExperimentLog, ExperimentStatus


class TestConfig:
    """Tests for configuration management."""

    def test_create_default_config(self):
        """Test creating a default configuration."""
        config = create_default_config(
            name="Test System",
            target_type="database-app",
            database_type="sqlite",
            database_connection="/path/to/db.sqlite",
        )

        assert config.target.name == "Test System"
        assert config.target.type == "database-app"
        assert config.database.type == "sqlite"
        assert config.database.connection == "/path/to/db.sqlite"

    def test_save_and_load_config(self, tmp_path):
        """Test saving and loading configuration."""
        config = create_default_config(
            name="Test System",
            database_type="sqlite",
            database_connection="test.db",
        )

        config_path = tmp_path / "config.yaml"
        save_config(config, config_path)

        loaded = load_config(config_path)

        assert loaded.target.name == config.target.name
        assert loaded.database.type == config.database.type

    def test_config_validation(self):
        """Test config version validation."""
        with pytest.raises(ValueError):
            Config(
                version="2.0",  # Unsupported version
                target={"name": "Test", "type": "database-app"},
            )


class TestSnapshot:
    """Tests for snapshot functionality."""

    def test_snapshot_creation(self):
        """Test creating a snapshot."""
        snapshot = Snapshot(
            id="test_snapshot_1",
            name="test",
            timestamp=datetime.now(),
            data={"users": [{"id": 1, "name": "Alice"}]},
        )

        assert snapshot.id == "test_snapshot_1"
        assert snapshot.name == "test"
        assert snapshot.checksum  # Checksum should be computed

    def test_snapshot_integrity(self):
        """Test snapshot integrity verification."""
        snapshot = Snapshot(
            id="test_snapshot_1",
            name="test",
            timestamp=datetime.now(),
            data={"users": [{"id": 1, "name": "Alice"}]},
        )

        assert snapshot.verify_integrity() is True

        # Modify data and verify integrity fails
        snapshot.data["users"].append({"id": 2, "name": "Bob"})
        assert snapshot.verify_integrity() is False

    def test_snapshot_save_and_load(self, tmp_path):
        """Test saving and loading snapshots."""
        snapshot = Snapshot(
            id="test_snapshot_1",
            name="test",
            timestamp=datetime.now(),
            data={"users": [{"id": 1, "name": "Alice"}]},
        )

        # Save as JSON
        filepath = snapshot.save(tmp_path, format="json")
        assert filepath.exists()

        # Load and verify
        loaded = Snapshot.load(filepath)
        assert loaded.id == snapshot.id
        assert loaded.data == snapshot.data
        assert loaded.checksum == snapshot.checksum


class TestDiff:
    """Tests for diff computation."""

    def test_detect_inserts(self):
        """Test detecting inserted rows."""
        before = Snapshot(
            id="before",
            name="before",
            timestamp=datetime.now(),
            data={"users": [{"id": 1, "name": "Alice"}]},
        )

        after = Snapshot(
            id="after",
            name="after",
            timestamp=datetime.now(),
            data={"users": [{"id": 1, "name": "Alice"}, {"id": 2, "name": "Bob"}]},
        )

        diff = compute_diff(before, after)

        assert diff.has_changes
        assert len(diff.inserts) >= 1

    def test_detect_updates(self):
        """Test detecting updated values."""
        before = Snapshot(
            id="before",
            name="before",
            timestamp=datetime.now(),
            data={"users": [{"id": 1, "name": "Alice"}]},
        )

        after = Snapshot(
            id="after",
            name="after",
            timestamp=datetime.now(),
            data={"users": [{"id": 1, "name": "Alicia"}]},  # Name changed
        )

        diff = compute_diff(before, after)

        assert diff.has_changes
        assert len(diff.updates) >= 1

    def test_detect_deletes(self):
        """Test detecting deleted rows."""
        before = Snapshot(
            id="before",
            name="before",
            timestamp=datetime.now(),
            data={"users": [{"id": 1, "name": "Alice"}, {"id": 2, "name": "Bob"}]},
        )

        after = Snapshot(
            id="after",
            name="after",
            timestamp=datetime.now(),
            data={"users": [{"id": 1, "name": "Alice"}]},  # Bob deleted
        )

        diff = compute_diff(before, after)

        assert diff.has_changes
        assert len(diff.deletes) >= 1

    def test_no_changes(self):
        """Test when there are no changes."""
        data = {"users": [{"id": 1, "name": "Alice"}]}

        before = Snapshot(
            id="before",
            name="before",
            timestamp=datetime.now(),
            data=data,
        )

        after = Snapshot(
            id="after",
            name="after",
            timestamp=datetime.now(),
            data=data.copy(),
        )

        diff = compute_diff(before, after)

        assert not diff.has_changes

    def test_diff_to_markdown(self):
        """Test markdown generation."""
        before = Snapshot(
            id="before",
            name="before",
            timestamp=datetime.now(),
            data={"users": [{"id": 1, "name": "Alice"}]},
        )

        after = Snapshot(
            id="after",
            name="after",
            timestamp=datetime.now(),
            data={"users": [{"id": 1, "name": "Alice"}, {"id": 2, "name": "Bob"}]},
        )

        diff = compute_diff(before, after)
        markdown = diff.to_markdown()

        assert "# Diff:" in markdown
        assert "before" in markdown
        assert "after" in markdown


class TestExperiment:
    """Tests for experiment management."""

    def test_experiment_creation(self):
        """Test creating an experiment."""
        exp = Experiment(
            id="exp_001",
            operation="Create Invoice",
            variant="baseline",
            hypothesis="Invoice will be created with status Draft",
        )

        assert exp.id == "exp_001"
        assert exp.operation == "Create Invoice"
        assert exp.status == ExperimentStatus.PLANNED

    def test_experiment_to_markdown(self):
        """Test experiment markdown generation."""
        exp = Experiment(
            id="exp_001",
            operation="Create Invoice",
            variant="baseline",
            hypothesis="Invoice will be created with status Draft",
            conclusions=["Hypothesis confirmed", "Side effect on audit table"],
        )

        markdown = exp.to_markdown()

        assert "# Experiment: exp_001" in markdown
        assert "Create Invoice" in markdown
        assert "Hypothesis confirmed" in markdown

    def test_experiment_log(self, tmp_path):
        """Test experiment log CRUD operations."""
        exploration_path = tmp_path / "blackbox-exploration"
        exploration_path.mkdir()

        log = ExperimentLog(exploration_path)

        # Create
        exp = log.create(
            operation="Create Invoice",
            variant="baseline",
            hypothesis="Test hypothesis",
        )

        assert exp.id is not None

        # List
        experiments = log.list()
        assert len(experiments) >= 1

        # Get
        retrieved = log.get(exp.id)
        assert retrieved is not None
        assert retrieved.operation == "Create Invoice"

        # List by operation
        invoice_exps = log.list(operation="Create Invoice")
        assert len(invoice_exps) >= 1

    def test_experiment_stats(self, tmp_path):
        """Test experiment statistics."""
        exploration_path = tmp_path / "blackbox-exploration"
        exploration_path.mkdir()

        log = ExperimentLog(exploration_path)

        # Create several experiments
        log.create(operation="Create Invoice", variant="v1")
        log.create(operation="Create Invoice", variant="v2")
        log.create(operation="Post Invoice", variant="v1")

        stats = log.get_stats()

        assert stats["total_experiments"] == 3
        assert "Create Invoice" in stats["by_operation"]
        assert stats["by_operation"]["Create Invoice"] == 2


class TestSQLiteAdapter:
    """Tests for SQLite adapter."""

    @pytest.fixture
    def test_db(self, tmp_path):
        """Create a test SQLite database."""
        db_path = tmp_path / "test.db"
        conn = sqlite3.connect(str(db_path))
        cursor = conn.cursor()

        # Create test schema
        cursor.execute(
            """
            CREATE TABLE users (
                id INTEGER PRIMARY KEY,
                name TEXT NOT NULL,
                email TEXT UNIQUE,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """
        )

        cursor.execute(
            """
            CREATE TABLE orders (
                id INTEGER PRIMARY KEY,
                user_id INTEGER REFERENCES users(id),
                amount DECIMAL(10,2),
                status TEXT DEFAULT 'pending'
            )
        """
        )

        # Insert test data
        cursor.execute("INSERT INTO users (name, email) VALUES ('Alice', 'alice@test.com')")
        cursor.execute("INSERT INTO users (name, email) VALUES ('Bob', 'bob@test.com')")
        cursor.execute("INSERT INTO orders (user_id, amount, status) VALUES (1, 100.50, 'pending')")

        conn.commit()
        conn.close()

        return db_path

    def test_capture_state(self, test_db):
        """Test capturing database state."""
        from blackbox.adapters.sqlite import SQLiteAdapter

        config = create_default_config(
            name="Test",
            database_type="sqlite",
            database_connection=str(test_db),
        )

        adapter = SQLiteAdapter(config)
        state = adapter.capture_state()

        assert "users" in state
        assert "orders" in state
        assert len(state["users"]) == 2
        assert len(state["orders"]) == 1

    def test_get_schema(self, test_db):
        """Test schema extraction."""
        from blackbox.adapters.sqlite import SQLiteAdapter

        config = create_default_config(
            name="Test",
            database_type="sqlite",
            database_connection=str(test_db),
        )

        adapter = SQLiteAdapter(config)
        schema = adapter.get_schema()

        assert "users" in schema
        assert "orders" in schema

        users_table = schema["users"]
        assert users_table.row_count == 2
        assert len(users_table.columns) == 4

        # Check column details
        name_col = next(c for c in users_table.columns if c.name == "name")
        assert not name_col.nullable

    def test_restore_state(self, test_db):
        """Test restoring database state."""
        from blackbox.adapters.sqlite import SQLiteAdapter

        config = create_default_config(
            name="Test",
            database_type="sqlite",
            database_connection=str(test_db),
        )

        adapter = SQLiteAdapter(config)

        # Capture initial state
        initial_state = adapter.capture_state()

        # Modify database
        adapter.connection.execute("INSERT INTO users (name, email) VALUES ('Charlie', 'c@test.com')")
        adapter.connection.commit()

        # Verify modification
        modified_state = adapter.capture_state()
        assert len(modified_state["users"]) == 3

        # Restore
        adapter.restore_state(initial_state)

        # Verify restoration
        restored_state = adapter.capture_state()
        assert len(restored_state["users"]) == 2

    def test_get_column_stats(self, test_db):
        """Test column statistics."""
        from blackbox.adapters.sqlite import SQLiteAdapter

        config = create_default_config(
            name="Test",
            database_type="sqlite",
            database_connection=str(test_db),
        )

        adapter = SQLiteAdapter(config)
        stats = adapter.get_column_stats("orders", "amount")

        assert stats["count"] == 1
        assert stats["min"] == 100.50
        assert stats["max"] == 100.50
        assert stats["null_count"] == 0
