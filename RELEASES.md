# Release process

Releases are created by pushing a version tag such as `v0.1.0`.

The `windows-release.yml` workflow then:

1. Builds the Python wheel and source distribution.
2. Builds and smoke-tests a standalone Windows x64 executable.
3. Creates a portable Windows ZIP containing the executable, README, and MIT licence.
4. Generates SHA-256 checksums.
5. Publishes all generated files as GitHub Release assets.

## Maintainer checklist

Before creating a tag:

- [ ] Update the version in `pyproject.toml` and `repo_hygiene_check.py`.
- [ ] Update `CHANGELOG.md`.
- [ ] Confirm CI passes on Windows, macOS, and Linux.
- [ ] Review the source and release notes.
- [ ] Create and push the matching `vX.Y.Z` tag from the tested commit.
- [ ] Verify every asset and checksum on the Releases page.

The workflow currently builds Windows x64 binaries. The wheel, source archive,
and GitHub-generated source archives are available for other platforms.
