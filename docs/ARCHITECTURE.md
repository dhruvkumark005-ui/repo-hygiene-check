# Architecture

Repo Quality Kit is a local-first Python command-line application and reusable GitHub composite Action.

## Runtime flow

1. The CLI parses the requested repository path and output options.
2. Path validation rejects missing paths and non-directory targets.
3. The audit engine checks for the presence and non-empty state of selected repository metadata and marker files.
4. Ecosystem detection identifies supported project families from known manifest and configuration markers.
5. The engine assembles a structured report with check evidence, totals, score, grade, and detected ecosystems.
6. A renderer emits text, JSON, Markdown, or GitHub Actions outputs.
7. The CLI returns a stable exit code so shell scripts and CI can make decisions.

## Trust and data boundaries

- The CLI does not execute code from the audited repository.
- The CLI does not upload the inspected repository or send telemetry.
- The reusable Action runs the same Python audit code inside the workflow runner.
- The example Action workflow requests only read access to repository contents.
- The score is a presence-based readiness signal, not a security or quality certification.

## Distribution

- Python wheel and source distribution for supported Python installations.
- Windows x64 standalone executable built in CI.
- Windows ZIP containing the executable, installer, uninstaller, README, and licence.
- SHA-256 checksums for release assets.
