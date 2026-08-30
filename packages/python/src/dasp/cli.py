from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Sequence

from .validation import DaspValidationError, DaspValidator


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validate a DASP JSON document")
    parser.add_argument("document", type=Path)
    parser.add_argument(
        "--schema",
        help="schema filename; defaults to whole-message selection by kind",
    )
    args = parser.parse_args(argv)
    validator = DaspValidator.from_default_resources()

    try:
        value = json.loads(args.document.read_text(encoding="utf-8"))
        if args.schema:
            validator.validate(value, args.schema)
        elif isinstance(value, dict):
            validator.validate_message(value)
        else:
            validator.validate(value, "envelope.schema.json")
    except (DaspValidationError, json.JSONDecodeError, OSError) as error:
        print(f"INVALID {args.document}: {error}")
        return 1

    print(f"VALID {args.document}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
