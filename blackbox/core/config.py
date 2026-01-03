"""
Configuration management for Black Box Discovery.

Handles loading, validation, and access to exploration configuration.
"""

from __future__ import annotations

import os
from pathlib import Path
from typing import Any, Literal, Optional

import yaml
from pydantic import BaseModel, Field, field_validator


class DatabaseConfig(BaseModel):
    """Database connection configuration."""

    type: Literal["sqlite", "postgres", "mysql", "oracle"] = "sqlite"
    connection: str = Field(description="Connection string or path to database")
    backup_before_experiment: bool = True
    schema_filter: Optional[list[str]] = Field(
        default=None, description="List of schemas to include (None = all)"
    )
    table_filter: Optional[list[str]] = Field(
        default=None, description="List of tables to include (None = all)"
    )


class UIConfig(BaseModel):
    """UI automation configuration."""

    type: Literal["none", "web-selenium", "desktop-pyautogui"] = "none"
    base_url: Optional[str] = None
    headless: bool = True
    screenshot_on_action: bool = False


class SandboxConfig(BaseModel):
    """Sandbox environment configuration."""

    strategy: Literal["database-copy", "docker", "vm", "none"] = "database-copy"
    reset_command: Optional[str] = None
    backup_path: Optional[str] = None


class ExplorationConfig(BaseModel):
    """Exploration behavior configuration."""

    max_experiments_per_operation: int = 100
    snapshot_format: Literal["json", "pickle"] = "json"
    diff_sensitivity: Literal["row", "field", "value"] = "field"
    auto_snapshot: bool = True
    verbose_logging: bool = True


class TargetConfig(BaseModel):
    """Target system configuration."""

    name: str = Field(description="Human-readable name for the target system")
    type: Literal["database-app", "web-app", "desktop-app", "api-service"] = "database-app"
    path: Optional[str] = Field(default=None, description="Path to target system")
    description: Optional[str] = None


class Config(BaseModel):
    """
    Main configuration for Black Box Discovery.

    This configuration is stored in .blackbox/config.yaml within the
    exploration directory.
    """

    version: str = "1.0"
    target: TargetConfig
    database: Optional[DatabaseConfig] = None
    ui: Optional[UIConfig] = None
    sandbox: SandboxConfig = Field(default_factory=SandboxConfig)
    exploration: ExplorationConfig = Field(default_factory=ExplorationConfig)

    @field_validator("version")
    @classmethod
    def validate_version(cls, v: str) -> str:
        """Ensure version is compatible."""
        major = int(v.split(".")[0])
        if major > 1:
            raise ValueError(f"Config version {v} not supported. Max supported: 1.x")
        return v


def load_config(path: Path | str) -> Config:
    """
    Load configuration from a YAML file.

    Args:
        path: Path to the config.yaml file or directory containing .blackbox/config.yaml

    Returns:
        Validated Config object

    Raises:
        FileNotFoundError: If config file doesn't exist
        ValueError: If config is invalid
    """
    path = Path(path)

    # If path is a directory, look for .blackbox/config.yaml
    if path.is_dir():
        config_path = path / ".blackbox" / "config.yaml"
    else:
        config_path = path

    if not config_path.exists():
        raise FileNotFoundError(f"Config file not found: {config_path}")

    with open(config_path, "r") as f:
        data = yaml.safe_load(f)

    return Config(**data)


def save_config(config: Config, path: Path | str) -> None:
    """
    Save configuration to a YAML file.

    Args:
        config: Config object to save
        path: Path to save the config (file or directory)
    """
    path = Path(path)

    # If path is a directory, save to .blackbox/config.yaml
    if path.is_dir():
        config_path = path / ".blackbox" / "config.yaml"
    else:
        config_path = path

    # Ensure parent directory exists
    config_path.parent.mkdir(parents=True, exist_ok=True)

    with open(config_path, "w") as f:
        yaml.dump(config.model_dump(exclude_none=True), f, default_flow_style=False, sort_keys=False)


def create_default_config(
    name: str,
    target_type: str = "database-app",
    database_type: str = "sqlite",
    database_connection: str = "",
) -> Config:
    """
    Create a default configuration for a new exploration.

    Args:
        name: Name of the target system
        target_type: Type of target (database-app, web-app, etc.)
        database_type: Type of database (sqlite, postgres, etc.)
        database_connection: Connection string or path

    Returns:
        Config object with defaults
    """
    return Config(
        target=TargetConfig(name=name, type=target_type),
        database=DatabaseConfig(type=database_type, connection=database_connection)
        if database_connection
        else None,
        sandbox=SandboxConfig(),
        exploration=ExplorationConfig(),
    )
