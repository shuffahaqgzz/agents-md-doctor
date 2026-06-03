# AGENTS.md Doctor Agent Guide

## Repository Structure

- `src/agents_md_doctor/` contains the analyzer, CLI, and report rendering code.
- `tests/` contains `unittest` coverage for analyzer behavior, CLI behavior, and
  subprocess execution.
- `README.md` documents install, run, output, examples, testing, security, and
  limitations.
- `pyproject.toml` defines package metadata and the `agents-md-doctor` console
  script.

## Setup Commands

```bash
python -m venv .venv
. .venv/bin/activate
python -m pip install -e .
```

For local execution without installation:

```bash
PYTHONPATH=src python -m agents_md_doctor --help
```

## Test Commands

Focused test suite:

```bash
PYTHONDONTWRITEBYTECODE=1 python -m unittest discover -s tests -v
```

Compile and import checks:

```bash
PYTHONPYCACHEPREFIX=/tmp/agents-md-doctor-pycache python -m compileall -q src tests
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src python -m agents_md_doctor --help
```

## Build And Lint Commands

There is no dedicated lint tool in v0.1.0. Use the compile command above before
handoff. If packaging verification is needed, prefer standard-library or
existing-tool commands before adding dependencies.

## Coding Rules

- Preserve the standard `src/` package layout.
- Keep tests in `unittest` unless a concrete project need justifies changing
  the test framework.
- Keep CLI behavior small, explicit, and covered by tests.
- Prefer pure functions for analyzer and rendering logic.
- Keep user-facing strings clear and stable enough for documentation examples.

## Security Rules

- Do not print secrets, tokens, passwords, private keys, session cookies, or
  `.env` values.
- Do not read, print, stage, commit, or modify local secret files.
- Redact accidental secret exposure as `[REDACTED]` and recommend rotation.
- The CLI should not require network access for normal operation.
- Do not add dependencies with unclear maintenance or security posture.

## Forbidden Commands

Do not run destructive commands without explicit approval, including:

- `rm -rf`
- `git reset --hard`
- `git clean -fd`
- force push commands
- destructive database statements such as `DROP`, `TRUNCATE`, or unscoped
  `DELETE`
- broad permission changes such as `chmod -R 777`

## Dependency Policy

- Prefer zero new dependencies.
- If a dependency is necessary, document why it materially improves the project.
- Keep `pyproject.toml` intentional and avoid native-build or network-required
  runtime dependencies for this CLI.
- Do not change `requires-python` unless explicitly approved.

## Pull Request Checklist

Before handoff, include:

- Tests passed, with exact commands and exit codes.
- Compile/import checks passed, with exact commands and exit codes.
- Summary of changed files.
- Risk and rollback notes.
- Confirmation that cache/build artifacts are not staged.
- Confirmation that no secrets were printed or committed.
