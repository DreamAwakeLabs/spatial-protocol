"""Runs the shared conformance corpus: every file in fixtures/valid passes, every file in fixtures/invalid fails."""

import hashlib
import json
from pathlib import Path

import pytest

import dasp

ROOT = dasp.SCHEMA_DIR.parent
FIXTURES = ROOT / "fixtures"
KINDS = json.loads((dasp.SCHEMA_DIR / "kinds.json").read_text())


def corpus(verdict: str) -> list[Path]:
    return sorted((FIXTURES / verdict).glob("*.json"))


def load(path: Path) -> object:
    return json.loads(path.read_text())


@pytest.mark.parametrize("path", corpus("valid"), ids=lambda p: p.name)
def test_valid_fixture_passes(path: Path) -> None:
    assert dasp.errors(load(path)) == []


@pytest.mark.parametrize("path", corpus("invalid"), ids=lambda p: p.name)
def test_invalid_fixture_fails(path: Path) -> None:
    assert dasp.errors(load(path))


def test_corpus_meets_the_alpha_floor() -> None:
    assert len(corpus("valid")) + len(corpus("invalid")) >= 20


def test_every_kind_with_a_payload_schema_has_a_valid_and_an_invalid_fixture() -> None:
    for verdict in ("valid", "invalid"):
        seen = {load(p).get("kind") for p in corpus(verdict)}
        assert set(KINDS) <= seen, f"{verdict}: no fixture for {sorted(set(KINDS) - seen)}"


def test_kinds_index_names_schemas_that_exist() -> None:
    for kind, schema in KINDS.items():
        assert (dasp.SCHEMA_DIR / schema).is_file(), f"{kind}: {schema}"


def test_every_schema_id_is_the_base_plus_its_file_name() -> None:
    for path in dasp.SCHEMA_DIR.glob("*.schema.json"):
        assert load(path)["$id"] == f"https://schemas.dreamawake.ai/dasp/0.1/{path.name}"


def test_sha256sums_lists_every_schema_file_with_its_hash() -> None:
    """Nodes that vendor the schemas pin them by this file; a schema edit without a new line here is caught."""
    lines = (dasp.SCHEMA_DIR / "SHA256SUMS").read_text().splitlines()
    files = sorted(p for p in dasp.SCHEMA_DIR.glob("*.json"))
    assert lines == [f"{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.name}" for p in files]


def test_transform_schema_accepts_the_spec_example_and_needs_a_frame() -> None:
    validator = dasp._validators()[0]["transform.schema.json"]
    example = {
        "frameId": "frame:installation",
        "positionM": {"x": 1.2, "y": -0.4, "z": 1.7},
        "rotation": {"x": 0.0, "y": 0.0, "z": 0.0, "w": 1.0},
    }
    assert validator.is_valid(example)
    assert not validator.is_valid({k: v for k, v in example.items() if k != "frameId"})


def test_inline_patterns_in_the_pinned_schemas_equal_the_shared_definitions() -> None:
    """The seven schemas older than alpha.1 are pinned by hash and keep their inline patterns; they must not drift."""
    shared = {load(dasp.SCHEMA_DIR / f"{n}.schema.json")["pattern"] for n in ("ulid", "capability-name")}
    props = {
        (path.name, key): prop["pattern"]
        for path in dasp.SCHEMA_DIR.glob("*-payload.schema.json")
        for key, prop in load(path)["properties"].items()
        if key in ("actionId", "eventId", "instanceId", "capability", "eventType") and "pattern" in prop
    }
    assert props and set(props.values()) <= shared, props
