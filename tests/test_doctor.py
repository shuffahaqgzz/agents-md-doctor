import io
import json
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))


from agents_md_doctor.analyzer import analyze_repository
from agents_md_doctor.cli import main


STRONG_AGENTS = """# Agent Guide

## Repository Structure
- `src/` contains implementation code.
- `tests/` contains unit and CLI tests.

## Setup Commands
```bash
python -m venv .venv
python -m pip install -e .
```

## Test Commands
```bash
python -m unittest discover -s tests
```

## Build And Lint Commands
```bash
python -m compileall src
```

## Coding Rules
- Keep modules small and preserve current style.

## Security Rules
- Never print secrets, tokens, passwords, private keys, or `.env` values.
- Redact sensitive logs as `[REDACTED]`.

## Forbidden Commands
- Do not run `rm -rf`, `git reset --hard`, or destructive database commands without approval.

## Dependency Policy
- Do not add dependencies without approval.
- Preserve lockfiles and the existing package manager.

## PR Checklist
- List tests, risk, rollback, and verification evidence before handoff.
"""


WEAK_AGENTS = """# Agent Guide

Please help with this repository.
"""


class AnalyzerTests(unittest.TestCase):
    def test_strong_agents_file_scores_ready_with_no_high_findings(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            (repo / "AGENTS.md").write_text(STRONG_AGENTS, encoding="utf-8")

            report = analyze_repository(repo)

        self.assertEqual(report.path.name, "AGENTS.md")
        self.assertGreaterEqual(report.score, 85)
        self.assertEqual(report.grade, "strong")
        self.assertFalse(
            [finding for finding in report.findings if finding.severity == "high"]
        )
        self.assertIn("HAS_TEST_COMMANDS", report.passed_checks)

    def test_missing_agents_file_reports_edge_case_and_zero_score(self):
        with tempfile.TemporaryDirectory() as tmp:
            report = analyze_repository(Path(tmp))

        self.assertEqual(report.score, 0)
        self.assertEqual(report.grade, "missing")
        self.assertEqual(report.findings[0].code, "AGENTS_MD_MISSING")
        self.assertEqual(report.findings[0].severity, "high")

    def test_weak_agents_file_reports_missing_security_and_dependency_policy(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            (repo / "AGENTS.md").write_text(WEAK_AGENTS, encoding="utf-8")

            report = analyze_repository(repo)

        codes = {finding.code for finding in report.findings}
        self.assertLess(report.score, 50)
        self.assertIn("MISSING_SECURITY_RULES", codes)
        self.assertIn("MISSING_DEPENDENCY_POLICY", codes)
        self.assertIn("WEAK_ACTIONABILITY", codes)


class CliTests(unittest.TestCase):
    def test_cli_scan_outputs_json_and_nonzero_exit_for_weak_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            (repo / "AGENTS.md").write_text(WEAK_AGENTS, encoding="utf-8")
            stdout = io.StringIO()

            with redirect_stdout(stdout):
                exit_code = main(["scan", str(repo), "--format", "json"])

        payload = json.loads(stdout.getvalue())
        self.assertEqual(exit_code, 1)
        self.assertEqual(payload["grade"], "weak")
        self.assertTrue(payload["findings"])
        self.assertTrue(payload["summary"]["disclaimer"].startswith("Heuristic"))

    def test_cli_help_lists_scan_command(self):
        stdout = io.StringIO()

        with redirect_stdout(stdout):
            exit_code = main(["--help"])

        self.assertEqual(exit_code, 0)
        self.assertIn("scan", stdout.getvalue())
        self.assertIn("AGENTS.md Doctor", stdout.getvalue())


if __name__ == "__main__":
    unittest.main()
