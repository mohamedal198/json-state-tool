#!/usr/bin/env python3
"""
JSON State Tools — CLI entry point.

Usage:
  python main.py <directory> [--no-recursive] [--export report.html]
"""

from __future__ import annotations

import argparse
import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from domain.analysis import build_report
from infrastructure.reader import collect_json_paths, read_all
from infrastructure.exporter import export_html
from interfaces.renderer import render_report


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="json-state-tools",
        description="⚙  Analyse JSON files at scale — clean, fast, structured.",
    )
    parser.add_argument(
        "directory",
        type=Path,
        help="Root directory to scan for JSON files.",
    )
    parser.add_argument(
        "--no-recursive",
        dest="recursive",
        action="store_false",
        default=True,
        help="Scan only the top-level directory (default: recursive).",
    )
    parser.add_argument(
        "--export",
        metavar="FILENAME",
        type=Path,
        default=None,
        help="Export an HTML report to the given file path.",
    )
    return parser


def main() -> None:
    parser = _build_parser()
    args = parser.parse_args()

    directory: Path = args.directory.resolve()
    if not directory.is_dir():
        print(f"Error: '{directory}' is not a directory.", file=sys.stderr)
        sys.exit(1)

    # 1. Discover
    paths = collect_json_paths(directory, recursive=args.recursive)
    if not paths:
        print(f"No JSON files found under '{directory}'.")
        sys.exit(0)

    print(f"Found {len(paths)} JSON file(s). Analysing…")

    # 2. Read concurrently
    results = asyncio.run(read_all(paths))

    # 3. Build domain report
    report = build_report(results)

    # 4. Render to terminal
    render_report(report)

    # 5. Optional HTML export
    if args.export is not None:
        export_path: Path = args.export
        if export_path.suffix == "":
            export_path = export_path.with_suffix(".html")
        export_html(report, export_path)
        print(f"✔  HTML report saved to '{export_path}'\n")


if __name__ == "__main__":
    main()
