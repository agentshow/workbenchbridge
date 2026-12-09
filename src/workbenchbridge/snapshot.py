"""Context Snapshot export.

A snapshot is a portable, non-data-bearing description of the bridge's
semantic contract, policy roles, logical sources and audit state. It is meant
for hand-off and review: another team or Agent can inspect *what the bridge
knows and how it is governed* without receiving raw business rows, user
tokens or connector filesystem paths.
"""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from . import __version__
from .audit import AuditLog
from .config import AppConfig
from .manifest import Manifest
from .policy import Policy

SNAPSHOT_VERSION = "workbenchbridge.context-snapshot/0.1"

_ROLE_KEYS = (
    "clearance",
    "regions",
    "max_rows",
    "mask_fields",
    "deny_metrics",
    "deny_entities",
    "allow_metrics",
    "allow_entities",
)
_ENTITY_KEYS = (
    "name",
    "description",
    "source",
    "key",
    "fields",
    "sensitivity",
    "mask_fields",
)


def _safe_role(role: dict[str, Any]) -> dict[str, Any]:
    return {key: role[key] for key in _ROLE_KEYS if key in role}


def _safe_entity(name: str, entity: dict[str, Any]) -> dict[str, Any]:
    payload = {key: entity[key] for key in _ENTITY_KEYS if key in entity}
    payload.setdefault("name", name)
    return payload


def build_snapshot(
    config: AppConfig,
    manifest: Manifest,
    policy: Policy,
    audit: AuditLog,
) -> dict[str, Any]:
    """Build a snapshot without reading source rows or writing any data."""

    audit_state = audit.verify()
    return {
        "snapshot_version": SNAPSHOT_VERSION,
        "product": {
            "name": "WorkbenchBridge",
            "version": __version__,
        },
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "manifest": {
            "version": manifest.version,
            "metrics": {
                name: manifest.metric_summary(name) for name in sorted(manifest.metrics)
            },
            "entities": {
                name: _safe_entity(name, entity)
                for name, entity in sorted(manifest.entities.items())
            },
        },
        "policy": {
            "roles": {
                name: _safe_role(role)
                for name, role in sorted(policy.roles.items())
            },
        },
        "sources": [
            {"name": connector.name, "type": connector.type}
            for connector in config.connectors
        ],
        "audit": {
            "valid": bool(audit_state.get("valid")),
            "checked": int(audit_state.get("checked", 0)),
            "last_hash": str(audit_state.get("last_hash", "GENESIS")),
        },
        "boundaries": {
            "raw_business_rows_included": False,
            "credentials_included": False,
            "connector_paths_included": False,
        },
    }
