# Repo Hygiene Check

A small, dependency-free Python command-line tool that checks whether a software
repository contains a few useful project-maintenance basics.

This is an early-stage utility. It reports whether common files and folders are
present; it does **not** evaluate the quality, correctness, security, or legal
validity of their contents.

## Checks

- README documentation
- An open-source licence file
- `.gitignore` rules
- Common project configuration (`pyproject.toml`, `package.json`,
  `Cargo.toml`, or `go.mod`)
- A `tests/` or `test/` directory
- At least one YAML workflow in `.github/workflows/`

## Requirements

- Python 3.10 or newer
- No third-party dependencies

## Usage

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

The command exits with:
- `0` when every check passes
- `1` when one or more checks are missing
- `2` when the supplied path is invalid or cannot be inspected

## Run tests

```bash
python -m unittest discover -s tests -v
```

## Limitations

A passing result only means the expected paths were found. The tool does not
inspect file contents, validate licence terms, run tests, or confirm that a
workflow succeeds.

## Contributing

Bug reports and focused improvements are welcome. Please include reproduction
steps and tests for behavioural changes.

## Licence

MIT. See [LICENSE](LICENSE).
