from __future__ import annotations

import argparse
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Sequence

from ._resources import ResourceNode, resource_directory
from .validation import DaspValidator


@dataclass(frozen=True, slots=True)
class FixtureFailure:
    name: str
    instance: str
    reason: str


@dataclass(frozen=True, slots=True)
class FixtureSummary:
    total: int
    valid: int
    invalid: int
    failures: tuple[FixtureFailure, ...]

    @property
    def passed(self) -> bool:
        return not self.failures


def _load_json(resource: ResourceNode | Path) -> Any:
    return json.loads(resource.read_text(encoding="utf-8"))


def run_fixtures(
    validator: DaspValidator | None = None,
    fixture_root: ResourceNode | Path | None = None,
) -> FixtureSummary:
    validator = validator or DaspValidator.from_default_resources()
    fixture_root = fixture_root or resource_directory("fixtures")
    manifest = _load_json(fixture_root.joinpath("manifest.json"))
    failures: list[FixtureFailure] = []
    valid_count = 0
    invalid_count = 0

    for case in manifest["cases"]:
        instance = _load_json(fixture_root.joinpath(case["instance"]))
        issues = validator.issues(instance, case["schema"])
        expected_valid = case["valid"]
        valid_count += int(expected_valid)
        invalid_count += int(not expected_valid)

        if expected_valid and issues:
            failures.append(
                FixtureFailure(
                    name=case["name"],
                    instance=case["instance"],
                    reason="; ".join(
                        f"{issue.path}: {issue.message}" for issue in issues
                    ),
                )
            )
        elif not expected_valid and not issues:
            failures.append(
                FixtureFailure(
                    name=case["name"],
                    instance=case["instance"],
                    reason="invalid fixture unexpectedly passed",
                )
            )

    return FixtureSummary(
        total=len(manifest["cases"]),
        valid=valid_count,
        invalid=invalid_count,
        failures=tuple(failures),
    )


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run bundled DASP conformance fixtures")
    parser.add_argument(
        "--fixtures",
        type=Path,
        help="override the bundled fixture directory",
    )
    args = parser.parse_args(argv)
    summary = run_fixtures(fixture_root=args.fixtures)

    for failure in summary.failures:
        print(f"FAIL {failure.instance}: {failure.reason}")
    print(
        f"DASP fixtures: {summary.total} total, {summary.valid} valid, "
        f"{summary.invalid} invalid, {len(summary.failures)} failures"
    )
    return 0 if summary.passed else 1
