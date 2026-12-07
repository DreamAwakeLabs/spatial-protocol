"""DASP v0.1 reference validator. The JSON Schemas in `schemas/` are the source of truth; this only loads and applies them."""

import json
from functools import cache
from pathlib import Path

from jsonschema import Draft202012Validator
from referencing import Registry, Resource

SCHEMA_DIR = Path(__file__).resolve().parents[3] / "schemas"


@cache
def _validators() -> tuple[dict[str, Draft202012Validator], dict[str, str]]:
    docs = [json.loads(p.read_text()) for p in sorted(SCHEMA_DIR.glob("*.schema.json"))]
    registry = Registry().with_resources((d["$id"], Resource.from_contents(d)) for d in docs)
    checker = Draft202012Validator.FORMAT_CHECKER
    validators = {
        d["$id"].rsplit("/", 1)[1]: Draft202012Validator(d, registry=registry, format_checker=checker) for d in docs
    }
    return validators, json.loads((SCHEMA_DIR / "kinds.json").read_text())


def errors(message: object) -> list[str]:
    """Why `message` is not a valid DASP envelope, each with its JSON pointer; empty when it is valid.

    The envelope is checked first, then the payload against the schema `schemas/kinds.json` names for its kind.
    A kind without a payload schema is checked at the envelope level only.
    """
    validators, kinds = _validators()
    found = [f"{e.message} at /{'/'.join(map(str, e.absolute_path))}" for e in validators["envelope.schema.json"].iter_errors(message)]
    if found:
        return found
    schema = kinds.get(message["kind"])
    if schema is None:
        return []
    return [
        f"payload: {e.message} at /payload/{'/'.join(map(str, e.absolute_path))}"
        for e in validators[schema].iter_errors(message["payload"])
    ]
