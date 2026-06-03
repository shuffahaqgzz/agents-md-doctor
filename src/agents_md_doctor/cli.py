from __future__ import annotations

import argparse
from pathlib import Path
import sys
from typing import Sequence

from .analyzer import analyze_repository
from .reporting import render_json, render_text


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="agents-md-doctor",
        description="AGENTS.md Doctor checks repository instructions for AI coding agents.",
    )
    subcommands = parser.add_subparsers(dest="command")

    scan = subcommands.add_parser(
        "scan",
        help="Scan a repository directory or AGENTS.md file.",
    )
    scan.add_argument(
        "path",
        nargs="?",
        default=".",
        help="Repository directory or AGENTS.md path. Defaults to current directory.",
    )
    scan.add_argument(
        "--format",
        choices=("text", "json"),
        default="text",
        help="Output format. Defaults to text.",
    )
    scan.add_argument(
        "--output",
        help="Write the report to this file instead of stdout.",
    )
    scan.add_argument(
        "--strict",
        action="store_true",
        help="Exit non-zero when any finding remains, even with a strong score.",
    )
    scan.set_defaults(handler=_handle_scan)

    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    try:
        args = parser.parse_args(argv)
    except SystemExit as exc:
        return int(exc.code)

    handler = getattr(args, "handler", None)
    if handler is None:
        parser.print_help()
        return 0

    return handler(args)


def _handle_scan(args: argparse.Namespace) -> int:
    report = analyze_repository(Path(args.path))
    if args.format == "json":
        output = render_json(report)
    else:
        output = render_text(report)

    if args.output:
        Path(args.output).write_text(output, encoding="utf-8")
    else:
        sys.stdout.write(output)

    if report.grade == "missing":
        return 2
    if args.strict and report.findings:
        return 1
    if report.score < 85:
        return 1
    return 0
