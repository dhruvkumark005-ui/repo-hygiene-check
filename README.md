<div align="center">

# Repo Quality Kit

**A local-first repository readiness auditor and reusable GitHub Action for healthier software projects.**

[![CI](https://github.com/dhruvkumark005-ui/repo-hygiene-check/actions/workflows/ci.yml/badge.svg)](https://github.com/dhruvkumark005-ui/repo-hygiene-check/actions/workflows/ci.yml)
[![CodeQL](https://github.com/dhruvkumark005-ui/repo-hygiene-check/actions/workflows/codeql.yml/badge.svg)](https://github.com/dhruvkumark005-ui/repo-hygiene-check/actions/workflows/codeql.yml)
![Python](https://img.shields.io/badge/python-3.10%2B-3776AB)
![License](https://img.shields.io/badge/license-MIT-green)
![Platforms](https://img.shields.io/badge/platforms-Windows%20%7C%20macOS%20%7C%20Linux-lightgrey)

</div>

---

## What problem it solves

Software repositories frequently begin without the basic files that make a project understandable, maintainable, and ready for collaboration. Developers often discover these gaps late: a README is missing, the licence is unclear, ignore rules are absent, tests or CI are not visible, or contribution and security guidance has never been written.

Repo Quality Kit provides one repeatable baseline check before a handoff, open-source release, or maintenance review. It detects ten repository-readiness signals across 14 development ecosystem families, identifies the exact file or folder evidence for each result, and returns a score that can be consumed locally or in CI.

It deliberately does **not** claim to find arbitrary source-code bugs, inspect vulnerabilities, run the target project's tests, validate licence terms, or certify software quality. Use dedicated tests, code review, dependency scanners, and security analysis for those jobs.

## What it does

Repo Quality Kit checks whether a software repository contains a useful set of maintenance and project-readiness signals. It recognizes project markers across 14 development ecosystems and reports evidence for each check.

It is designed for developers who want a quick, repeatable baseline—not a replacement for code review, security scanning, dependency analysis, or a real test suite.

> **Privacy by design:** audits run locally. The CLI does not execute the target project's code, upload repository contents, or send telemetry. The GitHub Action runs within the GitHub Actions runner and only publishes the configured step outputs.

## Demo

A terminal recording is the most accurate demonstration of this command-line tool. A short, real CLI recording will be added here after the first public release; no mock product screenshot is used.

To record one on Windows:

1. Open Windows Terminal or PowerShell in a sample repository.
2. Run `repoquality . --format markdown` and then `repoquality . --format json`.
3. Record the terminal for 5–10 seconds using OBS Studio or ShareX.
4. Trim the clip, keeping the command and actual output visible.
5. Export an optimized GIF to `docs/assets/cli-demo.gif` and add it to this section.

## Capabilities

- **10 readiness checks:** README, licence, ignore rules, build manifest, tests, CI, contribution guide, security policy, changelog, and code of conduct.
- **14 ecosystem families:** Python, JavaScript/TypeScript, Rust, Go, Java/Kotlin, .NET, C/C++, Ruby, PHP, Swift, Dart/Flutter, Elixir, Haskell, and R.
- **Four output formats:** readable text, JSON, Markdown, and GitHub Actions outputs.
- **Actionable exit codes:** missing checks and minimum-score thresholds can fail a CI job.
- **Reusable GitHub Action:** consume the audit result directly in your own workflow.
- **Windows distribution:** standalone Windows x64 executable, portable ZIP, per-user installer/uninstaller, and SHA-256 checksums.
- **Python distribution:** wheel and source archive for supported Python environments.

### Important scope

The score measures the presence of detectable repository signals. It does **not** certify code quality, validate licence compatibility, inspect source code for vulnerabilities, verify that tests pass, or prove that a workflow is correctly configured.

## Architecture

The tool is intentionally small and local-first. It has no web frontend, application database, or external API dependency.

```mermaid
flowchart TD
    A[Developer or CI runner] --> B[CLI argument parser]
    A2[GitHub Actions workflow] --> A3[Composite Action]
    A3 --> B
    B --> C[Path validation]
    C --> D[Repository audit engine]
    D --> E[Filesystem metadata and marker checks]
    E --> F[Structured audit report]
    F --> G[Text renderer]
    F --> H[JSON renderer]
    F --> I[Markdown renderer]
    F --> J[GitHub Actions output renderer]
    G --> K[Terminal]
    H --> K
    I --> K
    J --> L[Workflow outputs and exit status]
```

### Engineering decisions

- Python standard library for runtime operation; no third-party runtime dependencies.
- Read-only inspection of repository metadata and selected marker files.
- Explicit input-path validation and stable exit-code semantics.
- Structured report data separated from output renderers.
- Cross-platform automated tests and a dedicated Windows executable smoke test.
- SHA-256 hashes generated for published release assets.

## Installation

### Windows x64 — recommended

1. Open the [Releases page](https://github.com/dhruvkumark005-ui/repo-hygiene-check/releases).
2. Download `RepoQualityKit-windows-x64.zip`.
3. Extract the **entire** ZIP to a folder.
4. Open PowerShell in that extracted folder and run:

```powershell
Set-ExecutionPolicy -Scope Process Bypass
.\Install-RepoQualityKit.ps1
```

The installer copies `repoquality.exe` into `%LOCALAPPDATA%\Programs\RepoQualityKit` and adds that directory to the current user's PATH. Administrator privileges are not required. Open a new terminal and verify:

```powershell
repoquality --version
repoquality C:\path\to\your\project
```

For portable use without installation or PATH changes:

```powershell
.\repoquality.exe C:\path\to\your\project
```

To uninstall, run `Uninstall-RepoQualityKit.ps1` from the extracted release folder. The uninstaller removes the installed executable and its PATH entry; it does not modify your projects or report files.

**Windows trust note:** the initial executable is not code-signed. Windows may display a SmartScreen warning for an unfamiliar publisher. Download only from the official Releases page and verify the SHA-256 checksum. Do not bypass warnings for files from other sources.

### Python 3.10+ — Windows, macOS, and Linux

The wheel is pure Python and works on supported Python installations across Windows, macOS, and Linux. Install the published GitHub Release asset directly:

```bash
python -m pip install "https://github.com/dhruvkumark005-ui/repo-hygiene-check/releases/download/v0.2.0/repo_quality_kit-0.2.0-py3-none-any.whl"
repoquality --version
```

On systems where Python is named `python3`, substitute that command. For a clean installation, use a virtual environment. The source archive is also attached to the release.

**PyPI status:** the project has not been published to PyPI yet. Therefore `pip install repo-quality-kit` is not currently an installation route; use the official release URL above until a PyPI publication is announced.

## Quickstart

```powershell
repoquality .
repoquality . --format json
repoquality . --format markdown
repoquality . --min-score 80
```

### Why the command is named `repoquality`

The product is called **Repo Quality Kit**. Its installed terminal command is `repoquality`: short to type, easy to remember, and suitable for shell scripts and CI. The GitHub repository keeps the original `repo-hygiene-check` URL for continuity; the product and command name are intentionally cleaner.

### CLI reference

```text
repoquality [PATH] [--format text|json|markdown|github-actions]
            [--json] [--no-fail] [--min-score 0..100] [--version]
```

| Command or option | Purpose |
|---|---|
| `repoquality PATH` | Audit a directory and print a readable report |
| `--format json` | Emit machine-readable JSON |
| `--format markdown` | Emit a Markdown report |
| `--format github-actions` | Write supported outputs to `GITHUB_OUTPUT` |
| `--min-score 80` | Use a threshold: pass at 80 or above, fail below 80 |
| `--no-fail` | Always return success after reporting, overriding strict checks and the score threshold |
| `--version` | Print the installed version |

| Exit code | Meaning |
|---:|---|
| `0` | All checks passed, or `--no-fail` was requested |
| `1` | A readiness check is missing or the minimum score was not met |
| `2` | Invalid path or command-line arguments |

## GitHub Action

```yaml
name: Repository readiness

on:
  push:
    branches: [main]
  pull_request:
    branches: [main]

permissions:
  contents: read

jobs:
  readiness:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      - uses: dhruvkumark005-ui/repo-hygiene-check@v0.2.0
        id: repo-quality
        with:
          path: .
          fail-on-missing: 'true'
      - name: Display repository score
        run: echo "Repository score: ${{ steps.repo-quality.outputs.score }}/100"
```

Action outputs: `score`, `grade`, `passed`, `total`, and `ecosystems`.

## Development

Requirements: Python 3.10 or newer and Git.

```powershell
git clone https://github.com/dhruvkumark005-ui/repo-hygiene-check.git
cd repo-hygiene-check
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip build
python -m pip install -e .
python -m unittest discover -s tests -v
repoquality . --format json
python -m build
```

There are no application secrets or environment variables to configure. No `.env` file is required.

### Project layout

```text
repo-hygiene-check/
├── .github/
│   ├── ISSUE_TEMPLATE/       # Bug and feature request templates
│   └── workflows/            # CI, CodeQL, and Windows release automation
├── scripts/                  # Windows per-user installer and uninstaller
├── tests/                    # Standard-library unit and CLI tests
├── docs/                     # Project documentation and demo assets
├── action.yml                # Reusable GitHub composite Action
├── repo_quality_kit.py       # Current CLI and audit engine
├── repo_hygiene_check.py     # Backward-compatibility module
├── pyproject.toml            # Package metadata and console entry point
├── README.md                 # User and contributor overview
├── CONTRIBUTING.md           # Contribution workflow
├── SECURITY.md               # Vulnerability reporting policy
├── CHANGELOG.md              # Version history
└── LICENSE                   # MIT licence
```

### Development checks

| Command | Purpose |
|---|---|
| `python -m unittest discover -s tests -v` | Run the test suite |
| `python -m pip install -e .` | Install editable package locally |
| `repoquality . --format json` | Smoke-test the CLI |
| `python -m build` | Build wheel and source archive |

## Roadmap

- [x] Local-first repository readiness audit.
- [x] Ten checks with evidence and score output.
- [x] Four report formats and CI-friendly exit codes.
- [x] Reusable GitHub Action.
- [x] Cross-platform test matrix.
- [x] Windows x64 executable, installer, uninstaller, and portable ZIP pipeline.
- [x] Python wheel/source packaging and checksum generation.
- [ ] Add a recorded, real CLI demonstration.
- [ ] Add signed Windows binaries when a code-signing identity is available.
- [ ] Publish the Python package to PyPI after release verification.
- [ ] Expand ecosystem fixtures and compatibility tests based on maintainer and user feedback.

## Security and privacy

See [SECURITY.md](SECURITY.md). The CLI performs local, read-only repository checks. The GitHub Action requires only `contents: read` for the sample workflow. Do not provide repository contents or credentials to untrusted third-party actions.

## Contributing

Bug reports, focused improvements, and test cases are welcome. Read [CONTRIBUTING.md](CONTRIBUTING.md) before opening a pull request.

## Licence

MIT © 2026 dhruvkumark005-ui. See [LICENSE](LICENSE).
