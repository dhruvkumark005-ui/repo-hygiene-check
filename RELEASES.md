# Release process

Releases are built by GitHub Actions from the protected `main` branch. The workflow validates the release tag against the version in `pyproject.toml`, builds the packages and Windows executable, smoke-tests the outputs, generates checksums, and publishes a GitHub Release.

## Publish a release

1. Confirm the full CI matrix and CodeQL checks pass on `main`.
2. Confirm `pyproject.toml` and `repo_quality_kit.py` contain the same release version.
3. Update `CHANGELOG.md` and review the release diff.
4. Open **Actions → Repo Quality Kit Windows Release → Run workflow**.
5. Select `main` and enter the exact version tag, for example `v0.2.0`.
6. Run the workflow and inspect every job and asset.
7. Verify the published files and SHA-256 checksums on the Releases page.

Alternatively, a maintainer can push a matching `vX.Y.Z` tag after the release commit is on `main`.

## Assets

- `repoquality.exe` — standalone Windows x64 CLI.
- `RepoQualityKit-windows-x64.zip` — executable, installer, uninstaller, README, and MIT licence.
- `repo_quality_kit-<version>-py3-none-any.whl` — Python wheel.
- `repo_quality_kit-<version>.tar.gz` — source distribution.
- `SHA256SUMS.txt` — SHA-256 hashes for release assets.
- GitHub-generated source ZIP and TAR archives for the tagged source.

The standalone binary targets Windows x64. The Python wheel and source distribution support Python 3.10+ on supported platforms.

## Maintainer checklist

- [ ] Update package and module versions together.
- [ ] Update the changelog and release notes.
- [ ] Confirm all CI and CodeQL checks pass.
- [ ] Review package contents and executable behavior.
- [ ] Run the release workflow from `main`.
- [ ] Download and verify each release asset and checksum.
- [ ] Update the GitHub Action example to the new version tag.
