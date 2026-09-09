from __future__ import annotations

CURRENT_SCHEMA_VERSION = 1


def migrate_config(config: dict[str, object]) -> dict[str, object]:
    """Upgrade old state metadata without mutating the caller's object."""
    migrated = dict(config)
    version = int(migrated.get("schema_version", 1))
    if version > CURRENT_SCHEMA_VERSION:
        raise ValueError(
            f"Project schema {version} is newer than supported {CURRENT_SCHEMA_VERSION}."
        )
    migrated["schema_version"] = CURRENT_SCHEMA_VERSION
    return migrated
