# Design and scope

Repo Quality Kit is a local-first repository readiness auditor and reusable
GitHub Action.

## Architecture

- repo_quality_kit.py: audit engine, renderers, CLI, GitHub Actions outputs.
- action.yml: composite GitHub Action using the same Python engine.
- scripts/: optional per-user Windows installation and removal.
- .github/workflows/: test matrix, Action smoke test, code scanning, releases.

The CLI and Action share one implementation. PowerShell is used only for Windows
installation helpers. There is no server, telemetry, repository upload, or
third-party runtime dependency.

## Supported ecosystem markers

Python, JavaScript/TypeScript, Rust, Go, Java/Kotlin, .NET, C/C++, Ruby, PHP,
Swift, Dart/Flutter, Elixir, Haskell, and R.

## Scope boundaries

A passing check means only that a non-empty file or expected directory exists.
This is not a code-quality grade, security certification, licence validation,
test-coverage report, dependency audit, or proof that CI passes. The CLI states
these limitations in its output.

## Exit codes

- 0: checks passed, or --no-fail was supplied.
- 1: checks are missing or the requested minimum score was not met.
- 2: invalid path or command-line arguments.
