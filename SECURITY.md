# Security Policy

## Supported Versions

`agents-md-doctor` is currently at v0.1.0. Security fixes should target the
latest `main` branch unless a release branch is created later.

## Reporting a Vulnerability

Open a private report or contact the maintainer through the GitHub repository:

https://github.com/shuffahaqgzz/agents-md-doctor

Do not include live credentials, private keys, access tokens, session cookies,
or sensitive infrastructure details in public issues.

## Project Security Notes

- The CLI reads local `AGENTS.md` content and writes reports to stdout or a
  requested output file.
- The CLI does not require runtime network access.
- Reports may include snippets of file paths and finding descriptions, so avoid
  scanning sensitive files directly.
- If sensitive data is accidentally exposed, redact it as `[REDACTED]` and
  rotate the affected credential.
