# agents-md-doctor

`agents-md-doctor` is a small Python CLI that checks whether a repository
`AGENTS.md` file gives AI coding agents enough operational guidance.

The score is heuristic. It helps find missing setup, testing, security,
dependency, destructive-command, and review instructions, but it is not a
formal security audit.

## Install

From a local checkout:

```bash
python -m pip install -e .
```

For development without installing the package:

```bash
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src python -m agents_md_doctor --help
```

## Run

Scan the current directory:

```bash
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src python -m agents_md_doctor scan .
```

Template for scanning another repository:

```bash
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src python -m agents_md_doctor scan /path/to/repository
```

Template for scanning a specific `AGENTS.md` file:

```bash
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src python -m agents_md_doctor scan /path/to/AGENTS.md
```

After installation, this console-script template is also available:

```bash
agents-md-doctor scan .
```

## CLI Usage

```text
usage: agents-md-doctor [-h] {scan} ...
```

Commands:

- `scan [path]` checks a repository directory or an `AGENTS.md` file. The path
  defaults to the current directory.

Options for `scan`:

- `--format text` renders a human-readable report. This is the default.
- `--format json` renders structured JSON.
- `--output PATH` writes the rendered report to a file instead of stdout.
- `--strict` exits non-zero when any finding remains, even when the score is
  otherwise strong.

## Exit Codes

- `0`: `AGENTS.md` exists and the readiness score is at least 85. With
  `--strict`, there must also be no findings.
- `1`: `AGENTS.md` exists, but the score is below 85 or strict mode found at
  least one remaining finding.
- `2`: `AGENTS.md` is missing, or CLI argument parsing failed.

## Output Formats

Text output includes the scanned path, score, grade, high-severity finding
count, disclaimer, findings, recommendations, and passed checks.

```bash
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src python -m agents_md_doctor scan . --format text
```

JSON output includes the same report data in a stable object shape:

```bash
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src python -m agents_md_doctor scan . --format json
```

Write JSON to a file:

```bash
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src python -m agents_md_doctor scan . --format json --output /tmp/agents-md-doctor-report.json
```

Run strict mode:

```bash
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src python -m agents_md_doctor scan . --strict
```

## Examples

Check help:

```bash
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src python -m agents_md_doctor --help
```

Run the analyzer against this repository:

```bash
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src python -m agents_md_doctor scan . --format json
```

Installed console-script template:

```bash
agents-md-doctor scan . --format text
```

## Testing

Run focused tests:

```bash
PYTHONDONTWRITEBYTECODE=1 python -m unittest discover -s tests -v
```

Run compile/import checks:

```bash
PYTHONPYCACHEPREFIX=/tmp/agents-md-doctor-pycache python -m compileall -q src tests
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src python -m agents_md_doctor --help
```

## Security Notes

- The analyzer reads the requested `AGENTS.md` file and prints heuristic
  findings. Do not point it at sensitive files.
- The CLI does not need network access.
- The project has no runtime dependencies outside the Python standard library.
- Do not include secrets, tokens, private keys, passwords, or `.env` values in
  examples, reports, issues, or pull requests.
- If a secret is exposed in repository content or command output, redact it and
  rotate it.

## Limitations

- Keyword checks are heuristic and can produce false positives or false
  negatives.
- The score does not prove that agent instructions are complete, safe, or
  legally compliant.
- The analyzer checks the presence of operational guidance, not whether every
  instruction is correct for a specific environment.
- Only local filesystem input is supported in v0.1.0.
