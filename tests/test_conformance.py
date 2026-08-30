from __future__ import annotations

import json
import unittest
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator
from referencing import Registry, Resource


ROOT = Path(__file__).resolve().parents[1]
SCHEMA_DIR = ROOT / "schemas"
FIXTURE_DIR = ROOT / "fixtures"
MANIFEST_PATH = FIXTURE_DIR / "manifest.json"


def load_json(path: Path) -> Any:
    with path.open(encoding="utf-8") as source:
        return json.load(source)


def load_schemas() -> dict[str, dict[str, Any]]:
    return {
        path.name: load_json(path)
        for path in sorted(SCHEMA_DIR.glob("*.schema.json"))
    }


class ConformanceFixturesTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.schemas = load_schemas()
        resources = [
            (schema["$id"], Resource.from_contents(schema))
            for schema in cls.schemas.values()
        ]
        cls.registry = Registry().with_resources(resources)
        cls.manifest = load_json(MANIFEST_PATH)

    def validator_for(self, schema_name: str) -> Draft202012Validator:
        schema = self.schemas[schema_name]
        return Draft202012Validator(
            schema,
            registry=self.registry,
            format_checker=Draft202012Validator.FORMAT_CHECKER,
        )

    def test_all_schemas_are_valid_draft_2020_12(self) -> None:
        for name, schema in self.schemas.items():
            with self.subTest(schema=name):
                self.assertEqual(
                    schema.get("$schema"),
                    "https://json-schema.org/draft/2020-12/schema",
                )
                self.assertIn("$id", schema)
                Draft202012Validator.check_schema(schema)

    def test_manifest_declares_each_fixture_once(self) -> None:
        cases = self.manifest["cases"]
        declared = [case["instance"] for case in cases]
        names = [case["name"] for case in cases]
        discovered = [
            str(path.relative_to(FIXTURE_DIR))
            for directory in ("valid", "invalid")
            for path in sorted((FIXTURE_DIR / directory).glob("*.json"))
        ]

        self.assertEqual(len(declared), len(set(declared)), "duplicate fixture entry")
        self.assertEqual(len(names), len(set(names)), "duplicate fixture name")
        self.assertEqual(set(declared), set(discovered))

    def test_conformance_manifest(self) -> None:
        for case in self.manifest["cases"]:
            with self.subTest(case=case["name"]):
                self.assertIn(case["schema"], self.schemas)
                instance = load_json(FIXTURE_DIR / case["instance"])
                errors = sorted(
                    self.validator_for(case["schema"]).iter_errors(instance),
                    key=lambda error: list(error.absolute_path),
                )

                if case["valid"]:
                    details = "\n".join(error.message for error in errors)
                    self.assertFalse(errors, details)
                else:
                    self.assertTrue(
                        errors,
                        f"invalid fixture unexpectedly passed: {case['instance']}",
                    )


if __name__ == "__main__":
    unittest.main()
