# Release process

A release can be created either by pushing a matching version tag or by
manually running the release workflow.

## Create a release from GitHub

1. Open the repository's **Actions** tab.
2. Select **Windows and Python releases**.
3. Select **Run workflow**.
4. Choose the tested `main` branch.
5. Enter the tag matching `pyproject.toml` (the current version is `v0.1.0`).
6. Run the workflow and inspect the build result.

The workflow validates the tag against the package version, builds and
smoke-tests a Windows x64 executable, creates a portable ZIP, builds a Python
wheel and source distribution, writes SHA-256 checksums, and creates the
GitHub Release.

## Release assets

- `repo-hygiene-check.exe` — standalone Windows x64 CLI
- `repo-hygiene-check-windows-x64.zip` — executable with README and MIT licence
- `.whl` — platform-independent Python wheel
- `.tar.gz` — Python source distribution
- `SHA256SUMS.txt` — SHA-256 hashes for the assets

GitHub also provides source-code ZIP and TAR archives for the tagged commit.

## Maintainer checklist

- [ ] Update the version in `pyproject.toml` and `repo_hygiene_check.py`.
- [ ] Update `CHANGELOG.md`.
- [ ] Confirm CI passes on Windows, macOS, and Linux.
- [ ] Review the source and release notes.
- [ ] Create the release using the workflow above or push the matching `vX.Y.Z` tag.
- [ ] Verify every asset and checksum on the Releases page.

The first standalone binary target is Windows x64. The wheel and source
distribution are installable on other supported platforms.
