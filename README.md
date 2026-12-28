# Repo Hygiene Check

[![Tests](https://github.com/dhruvkumark005-ui/repo-hygiene-check/actions/workflows/tests.yml/badge.svg)](https://github.com/dhruvkumark005-ui/repo-hygiene-check/actions/workflows/tests.yml)

A small, dependency-free Python command-line tool that checks whether a software
repository contains a few useful project-maintenance basics.

This is an early-stage utility. It checks for expected paths and non-empty files;
it does **not** evaluate the quality, correctness, security, or legal validity of
their contents.

## Checks

- Non-empty README documentation
- A non-empty open-source licence file
- Non-empty `.gitignore` rules
- Common project configuration (`pyproject.toml`, `package.json`,
  `Cargo.toml`, or `go.mod`)
- A `tests/` or `test/` directory
- At least one non-empty YAML file in `.github/workflows/`

## Requirements

- Python 3.10 or newer
- No third-party runtime dependencies

## Run from a checkout

Inspect the current directory:

```bash
python repo_hygiene_check.py .
```

Inspect another project:

```bash
python repo_hygiene_check.py /path/to/project
```

Print JSON for scripts or other tooling:

```bash
python repo_hygiene_check.py . --json
```

Show the installed version:

```bash
python repo_hygiene_check.py --version
```

## Install as a command

```bash
python -m pip install .
repo-hygiene-check /path/to/project
```

For local development, use an editable install:

```bash
python -m pip install -e .
```

## Exit codes

- `0` — every check passed
- `1` — one or more checks are missing
- `2` — the supplied path is invalid or cannot be inspected

## JSON output

The JSON report contains the absolute repository path, the number of passed
checks, the total number of checks, and an entry for each check. Each entry
contains its name, boolean result, and matching relative path (or `null`).

## Run tests

```bash
python -m unittest discover -s tests -v
```

## Limitations

A passing result means only that the expected files and folders were found and
that checked files are non-empty. The tool does not parse YAML, validate licence
terms, run a project's tests, inspect configuration semantics, or confirm that
a workflow succeeds.

## Contributing

Bug reports and focused improvements are welcome. See
[CONTRIBUTING.md](CONTRIBUTING.md) for development and pull request guidance.

## Security

Please see [SECURITY.md](SECURITY.md) for vulnerability-reporting guidance.

## Licence

MIT. See [LICENSE](LICENSE).
