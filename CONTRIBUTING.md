# Contributing

Thanks for considering a contribution.

## Before opening an issue

Search existing issues first. For a bug report, include:

- The operating system and Python version.
- The command you ran.
- The smallest project layout that reproduces the problem.
- The expected result and the actual result.

Do not attach private repositories, credentials, API keys, or customer data.

## Development setup

The runtime has no third-party dependencies. Python 3.10 or newer is required.

```bash
git clone https://github.com/dhruvkumark005-ui/repo-hygiene-check.git
cd repo-hygiene-check
python -m unittest discover -s tests -v
python repo_hygiene_check.py .
```

To test the packaged command locally:

```bash
python -m pip install -e .
repo-hygiene-check .
```

## Pull requests

- Keep changes focused and explain the user problem they solve.
- Add or update unit tests for behaviour changes.
- Update the README when command-line behaviour changes.
- Run the test suite before opening a pull request.
- Never include secrets, generated build artefacts, or unrelated formatting changes.

By submitting a contribution, you agree that it may be distributed under the
project's MIT licence.
