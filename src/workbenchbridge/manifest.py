"""Semantic manifest loading and validation.

A manifest is the enterprise-owned contract between business language and
physical data sources. It contains entities, metrics, periods, owners and
lineage. It deliberately does not contain credentials or raw data.
"""

from __future__ import annotations

import json
from datetime import date
from pathlib import Path
from typing import Any


class ManifestError(ValueError):
    """Raised when the semantic manifest is invalid."""


def validate_manifest_data(data: Any) -> tuple[list[str], list[str]]:
    """Return actionable validation errors and non-blocking warnings.

    The runtime loader uses only ``errors`` so existing startup behavior stays
    fail-closed. The validation CLI also shows warnings to help operators catch
    incomplete but loadable manifests before a pilot.
    """

    errors: list[str] = []
    warnings: list[str] = []

    if not isinstance(data, dict):
        return ["Manifest root must be a JSON object."], warnings

    metrics = data.get("metrics")
    if not isinstance(metrics, dict) or not metrics:
        errors.append("Manifest must define at least one metric.")
        metrics = {}

    for name, metric in metrics.items():
        if not isinstance(name, str) or not name.strip():
            errors.append("Metric keys must be non-empty strings.")
            continue
        if not isinstance(metric, dict):
            errors.append(f"Metric '{name}' must be a JSON object.")
            continue
        for key in ("name", "sql", "region_column", "sources", "periods"):
            if key not in metric:
                errors.append(f"Metric '{name}' is missing required key '{key}'.")

        display_name = metric.get("name")
        if "name" in metric and (not isinstance(display_name, str) or not display_name.strip()):
            errors.append(f"Metric '{name}' key 'name' must be a non-empty string.")

        sql = metric.get("sql")
        if "sql" in metric:
            if not isinstance(sql, str) or not sql.strip():
                errors.append(f"Metric '{name}' key 'sql' must be a non-empty string.")
            elif "/*REGION_FILTER*/" not in sql:
                errors.append(
                    f"Metric '{name}' SQL must contain the /*REGION_FILTER*/ marker."
                )

        region_column = metric.get("region_column")
        if "region_column" in metric and (
            not isinstance(region_column, str) or not region_column.strip()
        ):
            errors.append(f"Metric '{name}' key 'region_column' must be a non-empty string.")

        sources = metric.get("sources")
        if "sources" in metric:
            if not isinstance(sources, list) or not sources:
                errors.append(f"Metric '{name}' key 'sources' must be a non-empty list.")
            elif any(not isinstance(item, str) or not item.strip() for item in sources):
                errors.append(f"Metric '{name}' key 'sources' must contain non-empty strings.")

        periods = metric.get("periods")
        if "periods" in metric:
            if not isinstance(periods, dict) or not periods:
                errors.append(f"Metric '{name}' must define at least one period.")
            else:
                for period_name, period in periods.items():
                    if not isinstance(period_name, str) or not period_name.strip():
                        errors.append(f"Metric '{name}' has an empty period name.")
                        continue
                    if not isinstance(period, dict):
                        errors.append(
                            f"Metric '{name}' period '{period_name}' must be a JSON object."
                        )
                        continue
                    start = _parse_date(period.get("start"))
                    end = _parse_date(period.get("end"))
                    if start is None:
                        errors.append(
                            f"Metric '{name}' period '{period_name}' has invalid or missing 'start' (expected YYYY-MM-DD)."
                        )
                    if end is None:
                        errors.append(
                            f"Metric '{name}' period '{period_name}' has invalid or missing 'end' (expected YYYY-MM-DD)."
                        )
                    if start is not None and end is not None:
                        if start >= end:
                            errors.append(
                                f"Metric '{name}' period '{period_name}' must have start before end."
                            )
                default_period = metric.get("default_period")
                if default_period is not None and not isinstance(default_period, str):
                    errors.append(f"Metric '{name}' default_period must be a string.")
                elif default_period is not None and default_period not in periods:
                    errors.append(
                        f"Metric '{name}' default_period '{default_period}' is not defined in periods."
                    )
                elif default_period is None:
                    warnings.append(
                        f"Metric '{name}' has no default_period; callers must always pass a period."
                    )

        dimensions = metric.get("dimensions")
        if dimensions is not None and not isinstance(dimensions, dict):
            errors.append(f"Metric '{name}' key 'dimensions' must be a JSON object.")
        elif isinstance(dimensions, dict) and any(key != "region" for key in dimensions):
            warnings.append(
                f"Metric '{name}' declares dimensions other than 'region'; 0.1 only executes region."
            )

        for key in ("description", "unit", "owner", "version", "sensitivity", "definition"):
            if key not in metric:
                warnings.append(f"Metric '{name}' is missing recommended key '{key}'.")

    entities = data.get("entities")
    if entities is not None:
        if not isinstance(entities, dict):
            errors.append("Manifest key 'entities' must be a JSON object.")
        else:
            for name, entity in entities.items():
                if not isinstance(name, str) or not name.strip():
                    errors.append("Entity keys must be non-empty strings.")
                    continue
                if not isinstance(entity, dict):
                    errors.append(f"Entity '{name}' must be a JSON object.")
                    continue
                for key in ("name", "connector", "table", "id_column", "region_column", "fields"):
                    if key not in entity:
                        errors.append(f"Entity '{name}' is missing required key '{key}'.")
                fields = entity.get("fields")
                if "fields" in entity and (
                    not isinstance(fields, list)
                    or not fields
                    or any(not isinstance(item, str) or not item.strip() for item in fields)
                ):
                    errors.append(
                        f"Entity '{name}' key 'fields' must be a non-empty list of strings."
                    )
                mask_fields = entity.get("mask_fields")
                if mask_fields is not None and (
                    not isinstance(mask_fields, list)
                    or any(not isinstance(item, str) or not item.strip() for item in mask_fields)
                ):
                    errors.append(f"Entity '{name}' key 'mask_fields' must be a list of strings.")
                related = entity.get("related")
                if related is not None:
                    if not isinstance(related, list):
                        errors.append(f"Entity '{name}' key 'related' must be a list.")
                    else:
                        for index, rel in enumerate(related):
                            _validate_related(name, index, rel, errors)

    return errors, warnings


def _parse_date(value: Any) -> date | None:
    if not isinstance(value, str) or len(value) != 10 or value[4] != "-" or value[7] != "-":
        return None
    try:
        return date.fromisoformat(value)
    except ValueError:
        return None


def _validate_related(entity_name: str, index: int, rel: Any, errors: list[str]) -> None:
    prefix = f"Entity '{entity_name}' related[{index}]"
    if not isinstance(rel, dict):
        errors.append(f"{prefix} must be a JSON object.")
        return
    for key in ("name", "connector", "table", "foreign_key", "columns"):
        if key not in rel:
            errors.append(f"{prefix} is missing required key '{key}'.")
    columns = rel.get("columns")
    if "columns" in rel and (
        not isinstance(columns, list)
        or not columns
        or any(not isinstance(item, str) or not item.strip() for item in columns)
    ):
        errors.append(f"{prefix} key 'columns' must be a non-empty list of strings.")
    limit = rel.get("limit")
    if limit is not None and (
        isinstance(limit, bool) or not isinstance(limit, int) or limit < 1
    ):
        errors.append(f"{prefix} key 'limit' must be a positive integer.")


class Manifest:
    def __init__(self, data: Any, path: Path):
        if not isinstance(data, dict):
            raise ManifestError(f"Invalid manifest {path}: Manifest root must be a JSON object.")
        self.path = path
        self.data = data
        self.version = str(data.get("version", "0.1"))
        self.metrics: dict[str, dict[str, Any]] = data.get("metrics", {})
        self.entities: dict[str, dict[str, Any]] = data.get("entities", {})
        self._validate()

    @classmethod
    def load(cls, path: str | Path) -> "Manifest":
        manifest_path = Path(path).expanduser().resolve()
        if not manifest_path.exists():
            raise ManifestError(f"Manifest not found: {manifest_path}")
        try:
            data = json.loads(manifest_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            raise ManifestError(f"Invalid JSON in manifest {manifest_path}: {exc}") from exc
        return cls(data, manifest_path)

    def _validate(self) -> None:
        errors, _ = validate_manifest_data(self.data)
        if errors:
            details = "\n".join(f"- {error}" for error in errors)
            raise ManifestError(f"Invalid manifest {self.path}:\n{details}")

    def metric(self, name: str) -> dict[str, Any]:
        try:
            return self.metrics[name]
        except KeyError as exc:
            raise ManifestError(f"Unknown metric: {name}") from exc

    def entity(self, name: str) -> dict[str, Any]:
        try:
            return self.entities[name]
        except KeyError as exc:
            raise ManifestError(f"Unknown entity: {name}") from exc

    def metric_summary(self, name: str) -> dict[str, Any]:
        metric = self.metric(name)
        return {
            "metric": name,
            "name": metric.get("name", name),
            "description": metric.get("description", ""),
            "definition": metric.get("definition", {}),
            "owner": metric.get("owner", "unknown"),
            "version": metric.get("version", "1.0"),
            "unit": metric.get("unit", ""),
            "sensitivity": metric.get("sensitivity", "internal"),
            "sources": metric.get("sources", []),
            "dimensions": metric.get("dimensions", {}),
            "periods": list(metric.get("periods", {}).keys()),
            "default_period": metric.get("default_period"),
        }
