#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path


def apply_replacements(text: str, replacements: dict[str, str]) -> str:
    # Deterministic application: longer keys first to avoid partial overlaps.
    for src in sorted(replacements.keys(), key=len, reverse=True):
        text = text.replace(src, replacements[src])
    return text


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Apply Korean broken/awkward phrase fixes via JSON replacement map."
    )
    parser.add_argument(
        "--map",
        default=str(Path("corrections") / "ko_word_fixes.json"),
        help="Path to JSON map (default: corrections/ko_word_fixes.json)",
    )
    parser.add_argument("--in", dest="in_path", help="Input file path (optional)")
    parser.add_argument("--out", dest="out_path", help="Output file path (optional)")
    args = parser.parse_args()

    map_path = Path(args.map)
    replacements = json.loads(map_path.read_text(encoding="utf-8"))
    if not isinstance(replacements, dict):
        raise SystemExit(f"Invalid map format: expected JSON object in {map_path}")

    if args.in_path:
        input_text = Path(args.in_path).read_text(encoding="utf-8")
    else:
        input_text = sys.stdin.read()

    output_text = apply_replacements(input_text, replacements)

    if args.out_path:
        Path(args.out_path).write_text(output_text, encoding="utf-8")
    else:
        sys.stdout.write(output_text)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())

