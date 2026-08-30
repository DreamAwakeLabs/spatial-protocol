from __future__ import annotations

import json
import math
import unittest
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator
from referencing import Registry, Resource


ROOT = Path(__file__).resolve().parents[1]
SCHEMA_DIR = ROOT / "schemas"
FIXTURE_DIR = ROOT / "fixtures"
MANIFEST_PATH = FIXTURE_DIR / "manifest.json"
CATALOG_DIR = ROOT / "catalogs"
SCENARIO_DIR = ROOT / "scenarios"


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
        schema_ids = [schema.get("$id") for schema in self.schemas.values()]
        self.assertEqual(len(schema_ids), len(set(schema_ids)), "duplicate schema $id")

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

    def test_conformance_vector_minimums(self) -> None:
        cases = self.manifest["cases"]
        valid_count = sum(case["valid"] for case in cases)
        invalid_count = sum(not case["valid"] for case in cases)

        self.assertGreaterEqual(valid_count, 20)
        self.assertGreaterEqual(invalid_count, 20)

    def test_every_core_message_kind_has_schema_and_valid_fixture(self) -> None:
        catalog = load_json(CATALOG_DIR / "message-kinds.v0.1.json")
        entries = catalog["messageKinds"]
        kinds = [entry["kind"] for entry in entries]
        schema_names = [entry["schema"] for entry in entries]
        discovered_message_schemas = {
            path.name for path in SCHEMA_DIR.glob("*-message.schema.json")
        }

        self.assertEqual(catalog["specVersion"], "0.1")
        self.assertEqual(len(kinds), len(set(kinds)), "duplicate message kind")
        self.assertEqual(
            len(schema_names), len(set(schema_names)), "duplicate message schema"
        )
        self.assertEqual(set(schema_names), discovered_message_schemas)

        valid_cases = [case for case in self.manifest["cases"] if case["valid"]]
        for entry in entries:
            with self.subTest(kind=entry["kind"]):
                matches = []
                for case in valid_cases:
                    if case["schema"] != entry["schema"]:
                        continue
                    instance = load_json(FIXTURE_DIR / case["instance"])
                    if instance.get("kind") == entry["kind"]:
                        matches.append(case)
                self.assertTrue(matches, "core message kind has no valid fixture")

    def test_protocol_error_fixture_relationships_are_coherent(self) -> None:
        error = load_json(FIXTURE_DIR / "valid/protocol-error-invalid-message.json")
        related_message_id = error["payload"]["relatedMessageId"]

        self.assertEqual(error["causationId"], related_message_id)
        self.assertEqual(error["correlationId"], related_message_id)
        self.assertNotEqual(error["messageId"], related_message_id)

    def test_lifecycle_fixture_relationships_are_coherent(self) -> None:
        hello = load_json(FIXTURE_DIR / "valid/node-hello.json")
        welcome = load_json(FIXTURE_DIR / "valid/node-welcome.json")
        heartbeat = load_json(FIXTURE_DIR / "valid/node-heartbeat.json")
        goodbye = load_json(FIXTURE_DIR / "valid/node-goodbye.json")
        offline = load_json(FIXTURE_DIR / "valid/node-offline.json")
        announce = load_json(FIXTURE_DIR / "valid/capability-announce.json")
        revoke = load_json(FIXTURE_DIR / "valid/capability-revoke.json")

        node_id = hello["source"]
        instance_id = hello["payload"]["instanceId"]

        self.assertEqual(hello["payload"]["nodeId"], node_id)
        self.assertEqual(welcome["target"], node_id)
        self.assertEqual(welcome["payload"]["nodeId"], node_id)
        self.assertEqual(welcome["payload"]["instanceId"], instance_id)
        self.assertEqual(
            welcome["payload"]["negotiatedSpecVersion"], welcome["specVersion"]
        )
        self.assertGreater(
            welcome["payload"]["heartbeatTimeoutMs"],
            welcome["payload"]["heartbeatIntervalMs"],
        )

        for message in (heartbeat, goodbye, announce, revoke):
            self.assertEqual(message["source"], node_id)
            self.assertEqual(message["payload"]["instanceId"], instance_id)

        self.assertEqual(offline["payload"]["nodeId"], node_id)
        self.assertEqual(offline["payload"]["instanceId"], instance_id)

    def test_core_type_catalogs(self) -> None:
        catalogs = (
            ("event-types.v0.1.json", "event-type.schema.json"),
            ("intent-types.v0.1.json", "intent-type.schema.json"),
        )

        for catalog_name, schema_name in catalogs:
            with self.subTest(catalog=catalog_name):
                catalog = load_json(CATALOG_DIR / catalog_name)
                entries = catalog["types"]
                names = [entry["type"] for entry in entries]

                self.assertEqual(catalog["specVersion"], "0.1")
                self.assertEqual(len(names), len(set(names)), "duplicate catalog type")

                validator = self.validator_for(schema_name)
                for entry in entries:
                    self.assertIn(
                        entry["participantAttribution"], ("required", "optional")
                    )
                    self.assertTrue(entry["description"])
                    self.assertFalse(list(validator.iter_errors(entry["type"])))
                    if entry["type"].startswith("participant."):
                        self.assertEqual(
                            entry["participantAttribution"], "required"
                        )

        event_catalog = load_json(CATALOG_DIR / "event-types.v0.1.json")
        object_interacted = next(
            entry for entry in event_catalog["types"]
            if entry["type"] == "object.interacted"
        )
        self.assertEqual(object_interacted["participantAttribution"], "required")

    def test_action_idempotency_and_ttl_scenario(self) -> None:
        scenario = load_json(SCENARIO_DIR / "action-idempotency-ttl.v0.1.json")
        validator = self.validator_for("action-request-message.schema.json")
        seen: dict[str, tuple[str, str]] = {}
        execution_count = 0

        for step in scenario["steps"]:
            request_path = (SCENARIO_DIR / step["request"]).resolve()
            request = load_json(request_path)
            errors = list(validator.iter_errors(request))
            self.assertFalse(errors, "\n".join(error.message for error in errors))

            action_id = request["payload"]["actionId"]
            semantic_request = {
                "sessionId": request.get("sessionId"),
                "source": request["source"],
                "target": request.get("target"),
                "payload": request["payload"],
            }
            fingerprint = json.dumps(
                semantic_request, sort_keys=True, separators=(",", ":")
            )

            expected = step["expect"]
            if action_id in seen:
                known_fingerprint, known_message_id = seen[action_id]
                if fingerprint == known_fingerprint:
                    actual = {"disposition": "deduplicate"}
                    self.assertEqual(request["messageId"], known_message_id)
                else:
                    actual = {
                        "disposition": "reject",
                        "code": "idempotencyConflict",
                    }
            else:
                now = datetime.fromisoformat(step["at"].replace("Z", "+00:00"))
                timestamp = datetime.fromisoformat(
                    request["timestamp"].replace("Z", "+00:00")
                )
                expires_at = timestamp + timedelta(milliseconds=request["ttlMs"])
                if now >= expires_at:
                    actual = {"disposition": "reject", "code": "expired"}
                else:
                    seen[action_id] = (fingerprint, request["messageId"])
                    execution_count += 1
                    actual = {"disposition": "execute"}

            self.assertEqual(actual, expected)

        self.assertEqual(execution_count, scenario["expectedExecutionCount"])

    def test_transform_normalization_scenario(self) -> None:
        scenario = load_json(SCENARIO_DIR / "transform-normalization.v0.1.json")
        validator = self.validator_for("transform.schema.json")
        tolerance = scenario["normalizationTolerance"]

        for case in scenario["cases"]:
            with self.subTest(case=case["name"]):
                transform = case["transform"]
                errors = list(validator.iter_errors(transform))
                self.assertFalse(errors, "\n".join(error.message for error in errors))

                rotation = transform["rotation"]
                norm = math.sqrt(
                    sum(component * component for component in rotation.values())
                )
                semantically_valid = abs(norm - 1.0) <= tolerance
                self.assertEqual(semantically_valid, case["semanticallyValid"])

    def test_stream_fixture_relationships_are_coherent(self) -> None:
        announce = load_json(FIXTURE_DIR / "valid/stream-announce-pose.json")
        revoke = load_json(FIXTURE_DIR / "valid/stream-revoke-pose.json")
        descriptors = announce["payload"]["streams"]
        stream_ids = [descriptor["streamId"] for descriptor in descriptors]

        self.assertEqual(len(stream_ids), len(set(stream_ids)))
        self.assertEqual(revoke["source"], announce["source"])
        self.assertEqual(revoke["sessionId"], announce["sessionId"])
        self.assertEqual(
            revoke["payload"]["instanceId"], announce["payload"]["instanceId"]
        )
        self.assertEqual(set(revoke["payload"]["streamIds"]), set(stream_ids))

    def test_state_fixture_relationships_are_coherent(self) -> None:
        request = load_json(FIXTURE_DIR / "valid/state-request-world.json")
        snapshot = load_json(FIXTURE_DIR / "valid/state-snapshot-world.json")

        self.assertEqual(snapshot["target"], request["source"])
        self.assertEqual(snapshot["source"], request["target"])
        self.assertEqual(snapshot["sessionId"], request["sessionId"])
        self.assertEqual(
            snapshot["payload"]["requestId"], request["payload"]["requestId"]
        )
        self.assertEqual(snapshot["causationId"], request["messageId"])
        self.assertEqual(snapshot["correlationId"], request["messageId"])
        self.assertEqual(
            snapshot["payload"]["stateType"], request["payload"]["stateType"]
        )
        self.assertEqual(
            snapshot["payload"]["scopeEntityId"], request["payload"]["scopeEntityId"]
        )
        self.assertGreaterEqual(
            snapshot["payload"]["revision"], request["payload"]["minimumRevision"]
        )

        captured_at = datetime.fromisoformat(
            snapshot["payload"]["capturedAt"].replace("Z", "+00:00")
        )
        emitted_at = datetime.fromisoformat(
            snapshot["timestamp"].replace("Z", "+00:00")
        )
        self.assertLessEqual(captured_at, emitted_at)


if __name__ == "__main__":
    unittest.main()
