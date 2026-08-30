from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Mapping

from jsonschema import Draft202012Validator
from referencing import Registry, Resource

from ._resources import ResourceNode, resource_directory, resource_file


@dataclass(frozen=True, slots=True)
class ValidationIssue:
    path: str
    schema_path: str
    message: str


class DaspValidationError(ValueError):
    def __init__(self, schema_name: str, issues: list[ValidationIssue]) -> None:
        self.schema_name = schema_name
        self.issues = tuple(issues)
        detail = "; ".join(f"{issue.path}: {issue.message}" for issue in issues)
        super().__init__(f"{schema_name} validation failed: {detail}")


def _load_json(resource: ResourceNode | Path) -> Any:
    return json.loads(resource.read_text(encoding="utf-8"))


def _json_pointer(parts: list[Any]) -> str:
    if not parts:
        return "/"
    escaped = [str(part).replace("~", "~0").replace("/", "~1") for part in parts]
    return "/" + "/".join(escaped)


class DaspValidator:
    """Validate DASP schemas and select core message schemas by message kind."""

    def __init__(
        self,
        schemas: Mapping[str, Mapping[str, Any]],
        message_schemas: Mapping[str, str],
    ) -> None:
        self.schemas = dict(schemas)
        self.message_schemas = dict(message_schemas)
        resources = [
            (schema["$id"], Resource.from_contents(schema))
            for schema in self.schemas.values()
        ]
        self._registry = Registry().with_resources(resources)

        for schema in self.schemas.values():
            Draft202012Validator.check_schema(schema)

    @classmethod
    def from_default_resources(cls) -> "DaspValidator":
        schema_root = resource_directory("schemas")
        schemas = {
            resource.name: _load_json(resource)
            for resource in sorted(schema_root.iterdir(), key=lambda item: item.name)
            if resource.is_file() and resource.name.endswith(".schema.json")
        }
        catalog = _load_json(resource_file("catalogs", "message-kinds.v0.1.json"))
        message_schemas = {
            entry["kind"]: entry["schema"] for entry in catalog["messageKinds"]
        }
        return cls(schemas, message_schemas)

    @classmethod
    def from_paths(
        cls, schema_directory: Path, message_catalog: Path
    ) -> "DaspValidator":
        schemas = {
            path.name: json.loads(path.read_text(encoding="utf-8"))
            for path in sorted(schema_directory.glob("*.schema.json"))
        }
        catalog = json.loads(message_catalog.read_text(encoding="utf-8"))
        message_schemas = {
            entry["kind"]: entry["schema"] for entry in catalog["messageKinds"]
        }
        return cls(schemas, message_schemas)

    def issues(self, instance: Any, schema_name: str) -> list[ValidationIssue]:
        try:
            schema = self.schemas[schema_name]
        except KeyError as error:
            raise KeyError(f"unknown DASP schema: {schema_name}") from error

        validator = Draft202012Validator(
            schema,
            registry=self._registry,
            format_checker=Draft202012Validator.FORMAT_CHECKER,
        )
        errors = sorted(
            validator.iter_errors(instance),
            key=lambda item: (
                tuple(str(part) for part in item.absolute_path),
                tuple(str(part) for part in item.absolute_schema_path),
            ),
        )
        return [
            ValidationIssue(
                path=_json_pointer(list(error.absolute_path)),
                schema_path=_json_pointer(list(error.absolute_schema_path)),
                message=error.message,
            )
            for error in errors
        ]

    def validate(self, instance: Any, schema_name: str) -> None:
        issues = self.issues(instance, schema_name)
        if issues:
            raise DaspValidationError(schema_name, issues)

    def validate_message(self, message: Mapping[str, Any]) -> None:
        kind = message.get("kind")
        if not isinstance(kind, str):
            self.validate(message, "envelope.schema.json")
            return

        schema_name = self.message_schemas.get(kind)
        if schema_name is not None:
            self.validate(message, schema_name)
            return

        if kind.startswith("x."):
            self.validate(message, "envelope.schema.json")
            return

        raise DaspValidationError(
            "message-kinds.v0.1.json",
            [
                ValidationIssue(
                    path="/kind",
                    schema_path="/messageKinds",
                    message=f"unknown non-extension message kind: {kind}",
                )
            ],
        )

    def parse_message(self, text: str) -> dict[str, Any]:
        try:
            value = json.loads(text)
        except json.JSONDecodeError as error:
            raise DaspValidationError(
                "JSON",
                [
                    ValidationIssue(
                        path="/",
                        schema_path="/",
                        message=f"invalid JSON at line {error.lineno}, column {error.colno}",
                    )
                ],
            ) from error

        if not isinstance(value, dict):
            raise DaspValidationError(
                "envelope.schema.json",
                [
                    ValidationIssue(
                        path="/",
                        schema_path="/type",
                        message="a DASP message must be a JSON object",
                    )
                ],
            )
        self.validate_message(value)
        return value
