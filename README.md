# Repo Quality Kit

[![Tests](https://github.com/dhruvkumark005-ui/repo-hygiene-check/actions/workflows/tests.yml/badge.svg)](https://github.com/dhruvkumark005-ui/repo-hygiene-check/actions/workflows/tests.yml)
[![CodeQL](https://github.com/dhruvkumark005-ui/repo-hygiene-check/actions/workflows/codeql.yml/badge.svg)](https://github.com/dhruvkumark005-ui/repo-hygiene-check/actions/workflows/codeql.yml)

A lightweight, local-first repository readiness auditor and reusable GitHub
Action. It checks common project-maintenance signals across 14 development
ecosystems and produces text, JSON, Markdown, or GitHub Actions output.

**No telemetry. No repository upload. No runtime dependencies.**

> A readiness score is a presence report, not a code-quality, licence, or
> security certification. The tool does not inspect source files, validate
> licence terms, run tests, scan dependencies, or prove that CI passes.

## Features

- Ten repository readiness checks: README, licence, .gitignore, build
  manifest, test directory, CI configuration, contribution guide, security
  policy, changelog, and code of conduct.
- Ecosystem markers for Python, JavaScript/TypeScript, Rust, Go, Java/Kotlin,
  .NET, C/C++, Ruby, PHP, Swift, Dart/Flutter, Elixir, Haskell, and R.
- A score from 0–100 with a transparent A–F grade and supporting file evidence.
- Text, JSON, Markdown, and GitHub Actions output.
- CI exit codes and optional minimum-score thresholds.
- A reusable composite GitHub Action.
- Windows x64 executable, per-user installer/uninstaller, portable ZIP,
  Python wheel, source distribution, and SHA-256 checksums in each release.

## Windows installation

1. Open the Releases page:
   https://github.com/dhruvkumark005-ui/repo-hygiene-check/releases
2. Download RepoQualityKit-windows-x64.zip.
3. Extract the complete ZIP.
4. Open PowerShell in the extracted folder.
5. Run:

~~~powershell
Set-ExecutionPolicy -Scope Process Bypass
.\Install-RepoQualityKit.ps1
~~~

The installer copies the standalone executable to
%LOCALAPPDATA%\Programs\RepoQualityKit and adds that folder to your **user**
PATH. It does not require administrator rights. Open a new PowerShell window,
then run:

~~~powershell
repoquality --version
repoquality C:\path\to\your\project
repoquality C:\path\to\your\project --format json
repoquality C:\path\to\your\project --format markdown
~~~

To remove it, run Uninstall-RepoQualityKit.ps1 from the extracted release
folder. Your repositories and report files are not modified.

### Portable mode

No installation or PATH change is required:

~~~powershell
.\repoquality.exe C:\path\to\your\project
~~~

The standalone executable targets **Windows x64** and does not require a
separate Python installation. The Python wheel and source distribution are
available for other supported platforms.

### Windows security note

The first release is not code-signed. Windows SmartScreen or antivirus software
may show an unfamiliar-app warning. Download only from this repository's
official Releases page and verify files using SHA256SUMS.txt. Do not bypass a
warning for a file from an untrusted source.

## Python installation

Python 3.10 or newer:

~~~powershell
python -m pip install repo-quality-kit
repoquality --version
~~~

Or install the wheel from the Releases page:

~~~powershell
python -m pip install .\repo_quality_kit-0.2.0-py3-none-any.whl
~~~

## CLI usage

~~~text
repoquality [PATH] [--format text|json|markdown|github-actions]
            [--json] [--no-fail] [--min-score 0..100] [--version]
~~~

Examples:

~~~powershell
repoquality .
repoquality . --format json
repoquality . --format markdown
repoquality . --min-score 80
~~~

Exit codes:

- 0: all checks passed, or --no-fail was specified.
- 1: a check is missing or the requested minimum score was not met.
- 2: invalid path or command-line arguments.

## Use as a GitHub Action

Add this to a workflow in a repository:

~~~yaml
name: Repository readiness

on:
  pull_request:
  push:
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
      - name: Print score
        run: echo "Repository score: ${{ steps.repo-quality.outputs.score }}/100"
~~~

The Action exposes score, grade, passed, total, and ecosystems outputs.
Set fail-on-missing to false to report without failing the workflow step.

## Development

~~~powershell
python -m pip install -e .
python -m unittest discover -s tests -v
repoquality . --format json
~~~

GitHub workflows test Python 3.10, 3.12, and 3.14 on Windows, macOS, and
Linux, run the reusable Action, and smoke-test the packaged Windows executable.

See docs.md, CONTRIBUTING.md, SECURITY.md, and RELEASES.md.

## Licence

MIT. See LICENSE.
