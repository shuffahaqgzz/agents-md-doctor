from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import re
from typing import Iterable


DISCLAIMER = (
    "Heuristic AGENTS.md readiness score only. This is not a formal security "
    "audit and does not prove that a repository is safe for AI coding agents."
)


@dataclass(frozen=True)
class Finding:
    code: str
    severity: str
    title: str
    message: str
    recommendation: str


@dataclass(frozen=True)
class SectionCheck:
    code: str
    title: str
    weight: int
    severity: str
    keywords: tuple[str, ...]
    message: str
    recommendation: str


@dataclass(frozen=True)
class Report:
    path: Path
    score: int
    grade: str
    findings: list[Finding]
    passed_checks: list[str]
    summary: dict[str, str | int]


SECTION_CHECKS: tuple[SectionCheck, ...] = (
    SectionCheck(
        code="MISSING_REPOSITORY_STRUCTURE",
        title="Repository structure guidance is missing",
        weight=10,
        severity="medium",
        keywords=(
            "repository structure",
            "project structure",
            "important paths",
            "src/",
            "tests/",
        ),
        message="AGENTS.md does not clearly describe important repository paths.",
        recommendation="Add a repository structure section listing key directories and their purpose.",
    ),
    SectionCheck(
        code="MISSING_SETUP_COMMANDS",
        title="Setup commands are missing",
        weight=12,
        severity="high",
        keywords=(
            "setup",
            "install",
            "quick start",
            "python -m venv",
            "pip install",
            "npm install",
            "pnpm install",
        ),
        message="AGENTS.md does not give agents a concrete setup path.",
        recommendation="Add copyable setup commands for a fresh checkout.",
    ),
    SectionCheck(
        code="MISSING_TEST_COMMANDS",
        title="Test commands are missing",
        weight=12,
        severity="high",
        keywords=(
            "test",
            "unittest",
            "pytest",
            "npm test",
            "go test",
            "cargo test",
        ),
        message="AGENTS.md does not identify how agents should verify behavior.",
        recommendation="Add focused and full test commands expected before handoff.",
    ),
    SectionCheck(
        code="MISSING_BUILD_OR_LINT_COMMANDS",
        title="Build or lint commands are missing",
        weight=8,
        severity="medium",
        keywords=(
            "lint",
            "build",
            "typecheck",
            "compileall",
            "ruff",
            "mypy",
            "npm run build",
        ),
        message="AGENTS.md does not include build, lint, typecheck, or compile commands.",
        recommendation="Add the relevant build, lint, typecheck, or compile command.",
    ),
    SectionCheck(
        code="MISSING_CODING_RULES",
        title="Coding rules are missing",
        weight=10,
        severity="medium",
        keywords=(
            "coding rules",
            "code style",
            "conventions",
            "style",
            "patterns",
            "module boundaries",
        ),
        message="AGENTS.md does not explain local coding conventions.",
        recommendation="Add concise rules for preserving existing style and module boundaries.",
    ),
    SectionCheck(
        code="MISSING_SECURITY_RULES",
        title="Security rules are missing",
        weight=16,
        severity="high",
        keywords=(
            "security",
            "secret",
            "token",
            "password",
            "private key",
            "redact",
            "auth",
        ),
        message="AGENTS.md does not give agents security constraints.",
        recommendation="Add rules for secrets, credentials, sensitive logs, auth, and permissions.",
    ),
    SectionCheck(
        code="MISSING_FORBIDDEN_COMMANDS",
        title="Forbidden or approval-required commands are missing",
        weight=14,
        severity="high",
        keywords=(
            "forbidden",
            "approval",
            "destructive",
            "rm -rf",
            "git reset --hard",
            "delete",
            "drop database",
        ),
        message="AGENTS.md does not list destructive commands requiring explicit approval.",
        recommendation="Add forbidden command examples for filesystem, Git, database, and production actions.",
    ),
    SectionCheck(
        code="MISSING_DEPENDENCY_POLICY",
        title="Dependency install policy is missing",
        weight=10,
        severity="medium",
        keywords=(
            "dependency",
            "dependencies",
            "package manager",
            "lockfile",
            "pip install",
            "npm install",
            "cargo add",
        ),
        message="AGENTS.md does not define when agents may add dependencies.",
        recommendation="Add a dependency policy covering package manager choice, lockfiles, and approvals.",
    ),
    SectionCheck(
        code="MISSING_PR_CHECKLIST",
        title="Pull request checklist is missing",
        weight=10,
        severity="medium",
        keywords=(
            "pull request",
            "pr checklist",
            "review checklist",
            "tests passed",
            "validation",
            "rollback",
        ),
        message="AGENTS.md does not describe expected final evidence for a change.",
        recommendation="Add a PR/checkoff section with validation, risk, and rollback expectations.",
    ),
)


def analyze_repository(path: str | Path) -> Report:
    target = _resolve_agents_path(Path(path))

    if not target.exists():
        finding = Finding(
            code="AGENTS_MD_MISSING",
            severity="high",
            title="AGENTS.md file is missing",
            message="No AGENTS.md file was found at the requested repository path.",
            recommendation="Create AGENTS.md with setup, test, security, dependency, and review instructions.",
        )
        return Report(
            path=target,
            score=0,
            grade="missing",
            findings=[finding],
            passed_checks=[],
            summary={
                "total_findings": 1,
                "high_findings": 1,
                "disclaimer": DISCLAIMER,
            },
        )

    content = target.read_text(encoding="utf-8")
    normalized = _normalize(content)
    score = 0
    findings: list[Finding] = []
    passed_checks: list[str] = []

    for check in SECTION_CHECKS:
        if _has_any_keyword(normalized, check.keywords):
            score += check.weight
            passed_checks.append(_passed_code(check.code))
            continue

        findings.append(
            Finding(
                code=check.code,
                severity=check.severity,
                title=check.title,
                message=check.message,
                recommendation=check.recommendation,
            )
        )

    if _has_actionable_details(content):
        score += 6
        passed_checks.append("ACTIONABLE_DETAILS")
    else:
        findings.append(
            Finding(
                code="WEAK_ACTIONABILITY",
                severity="medium",
                title="Instructions are not actionable enough",
                message="AGENTS.md is short or lacks concrete commands/checklists agents can follow.",
                recommendation="Add copyable commands, explicit bullets, and required validation evidence.",
            )
        )

    score = max(0, min(100, score))
    high_count = sum(1 for finding in findings if finding.severity == "high")

    return Report(
        path=target,
        score=score,
        grade=_grade(score),
        findings=findings,
        passed_checks=passed_checks,
        summary={
            "total_findings": len(findings),
            "high_findings": high_count,
            "disclaimer": DISCLAIMER,
        },
    )


def _resolve_agents_path(path: Path) -> Path:
    if path.name == "AGENTS.md":
        return path
    return path / "AGENTS.md"


def _normalize(content: str) -> str:
    return re.sub(r"\s+", " ", content.lower())


def _has_any_keyword(content: str, keywords: Iterable[str]) -> bool:
    return any(keyword.lower() in content for keyword in keywords)


def _has_actionable_details(content: str) -> bool:
    bullet_count = len(re.findall(r"(?m)^\s*[-*]\s+", content))
    has_code_block = "```" in content
    return len(content.strip()) >= 500 and bullet_count >= 5 and has_code_block


def _passed_code(missing_code: str) -> str:
    if missing_code.startswith("MISSING_"):
        return "HAS_" + missing_code.removeprefix("MISSING_")
    return "HAS_" + missing_code


def _grade(score: int) -> str:
    if score >= 85:
        return "strong"
    if score >= 70:
        return "ready"
    if score >= 50:
        return "partial"
    return "weak"
