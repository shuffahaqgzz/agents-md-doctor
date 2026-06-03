from __future__ import annotations

from dataclasses import asdict
import json
from typing import Any

from .analyzer import DISCLAIMER, Report


def render_text(report: Report) -> str:
    lines = [
        "AGENTS.md Doctor Report",
        "",
        f"Path: {report.path}",
        f"Heuristic Readiness Score: {report.score}/100",
        f"Grade: {report.grade}",
        f"High Severity Findings: {report.summary['high_findings']}",
        f"Disclaimer: {DISCLAIMER}",
        "",
        "Findings:",
    ]

    if report.findings:
        for finding in report.findings:
            lines.extend(
                [
                    f"- {finding.code} [{finding.severity}] {finding.title}",
                    f"  Finding: {finding.message}",
                    f"  Recommendation: {finding.recommendation}",
                ]
            )
    else:
        lines.append("- No findings. Keep AGENTS.md updated as workflows change.")

    lines.extend(["", "Passed Checks:"])
    if report.passed_checks:
        lines.extend(f"- {code}" for code in report.passed_checks)
    else:
        lines.append("- No checks passed.")

    return "\n".join(lines).rstrip() + "\n"


def render_json(report: Report) -> str:
    payload = asdict(report)
    payload["path"] = str(report.path)
    return json.dumps(_jsonable(payload), indent=2, sort_keys=True) + "\n"


def _jsonable(value: Any) -> Any:
    if isinstance(value, dict):
        return {key: _jsonable(item) for key, item in value.items()}
    if isinstance(value, list):
        return [_jsonable(item) for item in value]
    return value
