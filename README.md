# Repo Hygiene Check

[![Tests](https://github.com/dhruvkumark005-ui/repo-hygiene-check/actions/workflows/tests.yml/badge.svg)](https://github.com/dhruvkumark005-ui/repo-hygiene-check/actions/workflows/tests.yml)

A dependency-free Python command-line utility that checks whether a software
repository contains a few useful project-maintenance basics.

This is an early-stage utility. It checks for expected paths and non-empty files;
it does **not** evaluate the quality, correctness, security, or legal validity of
their contents.

## What it checks

- Non-empty README documentation
- A non-empty licence file
- Non-empty `.gitignore` rules
- Common project configuration (`pyproject.toml`, `package.json`,
  `Cargo.toml`, or `go.mod`)
- A `tests/` or `test/` directory
- At least one non-empty YAML file in `.github/workflows/`

## Requirements

- Python 3.10 or newer
- No third-party runtime dependencies

## Install from source

```bash
python -m pip install .
repo-hygiene-check .
```

For local development:

```bash
python -m pip install -e .
python -m unittest discover -s tests -v
```

## Windows options

### Standalone executable

Download `repo-hygiene-check-windows-x64.zip` from the GitHub Releases page,
extract it, and run in PowerShell:

```powershell
.\repo-hygiene-check.exe --version
.\repo-hygiene-check.exe C:\path\to\project
.\repo-hygiene-check.exe C:\path\to\project --json
```

The standalone `.exe` does not require a separate Python installation.

### Python wheel

If Python 3.10+ is installed, download the `.whl` asset from Releases and run:

```powershell
python -m pip install .\repo_hygiene_check-0.1.0-py3-none-any.whl
repo-hygiene-check .
```

The wheel is platform-independent. The standalone executable is currently built
for Windows x64.

## Command reference

```bash
repo-hygiene-check [PATH] [--json] [--version]
```

- `PATH`: project directory to inspect (defaults to the current directory)
- `--json`: emit machine-readable output
- `--version`: print the installed version

Exit codes:

- `0` — every check passed
- `1` — one or more checks are missing
- `2` — the supplied path is invalid or cannot be inspected

## Releases

Version tags matching `v*` trigger the Windows release workflow. Each release
is intended to include:

- A standalone Windows x64 executable (`.exe`)
- A portable Windows ZIP with the executable and documentation
- A Python wheel (`.whl`)
- A source distribution (`.tar.gz`)
- SHA-256 checksums for the release assets

GitHub automatically provides source-code ZIP and TAR archives for each release.
See [RELEASES.md](RELEASES.md) for the release process.

## Limitations

A passing result means only that the expected paths were found and that checked
files are non-empty. The tool does not parse YAML, validate licence terms, run a
project's tests, inspect configuration semantics, or confirm that a workflow
succeeds.

## Contributing and security

See [CONTRIBUTING.md](CONTRIBUTING.md) and [SECURITY.md](SECURITY.md).
Please do not include private repository contents, credentials, API keys, or
customer data in issues or pull requests.

## Licence

MIT. See [LICENSE](LICENSE).
