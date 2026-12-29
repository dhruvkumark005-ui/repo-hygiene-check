"""Audit repository readiness signals without reading project source code."""
from __future__ import annotations

import argparse
import json
import os
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Sequence

__version__ = "0.2.0"
TOOL_NAME = "Repo Quality Kit"


@dataclass(frozen=True)
class Check:
    key: str
    name: str
    paths: tuple[str, ...]
    kind: str = "files"


CHECKS = (
    Check("readme", "Project documentation", ("README.md", "README.rst", "README")),
    Check("license", "Open-source licence", ("LICENSE", "LICENSE.md", "LICENSE.txt", "COPYING", "COPYING.txt")),
    Check("gitignore", "Git ignore rules", (".gitignore",)),
    Check("manifest", "Build or dependency manifest", ()),
    Check("tests", "Test directory", ("tests", "test", "__tests__", "spec", "specs"), "directory"),
    Check("ci", "Continuous-integration configuration", (".gitlab-ci.yml", "azure-pipelines.yml", "Jenkinsfile", "bitbucket-pipelines.yml", ".circleci/config.yml", ".buildkite/pipeline.yml"), "ci"),
    Check("contributing", "Contribution guidelines", ("CONTRIBUTING.md", "CONTRIBUTING.rst", ".github/CONTRIBUTING.md")),
    Check("security", "Security policy", ("SECURITY.md", ".github/SECURITY.md")),
    Check("changelog", "Release history", ("CHANGELOG.md", "CHANGES.md", "HISTORY.md")),
    Check("conduct", "Code of conduct", ("CODE_OF_CONDUCT.md", ".github/CODE_OF_CONDUCT.md")),
)

MANIFESTS = (
    ("Python", ("pyproject.toml", "setup.py", "setup.cfg", "requirements.txt")),
    ("JavaScript / TypeScript", ("package.json",)),
    ("Rust", ("Cargo.toml",)),
    ("Go", ("go.mod",)),
    ("Java / Kotlin", ("pom.xml", "build.gradle", "build.gradle.kts")),
    (".NET", ("*.sln", "*.slnx", "*.csproj", "*.fsproj", "*.vbproj")),
    ("C / C++", ("CMakeLists.txt", "Makefile", "meson.build")),
    ("Ruby", ("Gemfile",)),
    ("PHP", ("composer.json",)),
    ("Swift", ("Package.swift",)),
    ("Dart / Flutter", ("pubspec.yaml",)),
    ("Elixir", ("mix.exs",)),
    ("Haskell", ("*.cabal",)),
    ("R", ("DESCRIPTION",)),
)


def _nonempty_file(path: Path) -> bool:
    try:
        return path.is_file() and path.stat().st_size > 0
    except OSError:
        return False


def _matching_files(root: Path, patterns: tuple[str, ...]) -> list[str]:
    found: list[str] = []
    for pattern in patterns:
        try:
            candidates = root.glob(pattern) if any(ch in pattern for ch in "*?[") else (root / pattern,)
            for item in candidates:
                if _nonempty_file(item):
                    relative = item.relative_to(root).as_posix()
                    if relative not in found:
                        found.append(relative)
        except OSError:
            continue
    return found


def _manifest_evidence(root: Path) -> tuple[list[str], list[str]]:
    ecosystems: list[str] = []
    evidence: list[str] = []
    for ecosystem, patterns in MANIFESTS:
        matches = _matching_files(root, patterns)
        if matches:
            ecosystems.append(ecosystem)
            evidence.extend(matches)
    return ecosystems, evidence


def _ci_evidence(root: Path) -> list[str]:
    evidence = _matching_files(root, CHECKS[5].paths)
    workflows = root / ".github" / "workflows"
    if workflows.is_dir():
        try:
            for item in workflows.iterdir():
                if item.suffix.lower() in {".yml", ".yaml"} and _nonempty_file(item):
                    relative = item.relative_to(root).as_posix()
                    if relative not in evidence:
                        evidence.append(relative)
        except OSError:
            pass
    return evidence


def audit_repository(path: Path | str) -> dict:
    """Return a JSON-serializable report of visible repository readiness signals."""
    try:
        root = Path(path).expanduser().resolve(strict=True)
    except (OSError, RuntimeError) as exc:
        raise ValueError(f"Cannot resolve repository path: {exc}") from exc
    if not root.is_dir():
        raise ValueError(f"Path is not a directory: {root}")

    ecosystems, manifests = _manifest_evidence(root)
    results = []
    for check in CHECKS:
        if check.key == "manifest":
            evidence = manifests
        elif check.kind == "directory":
            evidence = [name for name in check.paths if (root / name).is_dir()]
        elif check.kind == "ci":
            evidence = _ci_evidence(root)
        else:
            evidence = _matching_files(root, check.paths)
        results.append({"key": check.key, "name": check.name, "passed": bool(evidence), "evidence": evidence})

    passed = sum(1 for item in results if item["passed"])
    total = len(results)
    score = round((passed / total) * 100) if total else 100
    grade = "A" if score >= 90 else "B" if score >= 80 else "C" if score >= 70 else "D" if score >= 60 else "F"
    return {
        "schema_version": 1,
        "tool": {"name": TOOL_NAME, "version": __version__},
        "repository": str(root),
        "ecosystems": ecosystems,
        "summary": {"passed": passed, "total": total, "score": score, "grade": grade},
        "checks": results,
        "limitations": [
            "This report checks for the presence of files and folders only.",
            "It does not inspect source code, validate licence terms, run tests, scan dependencies, or prove that CI passes.",
        ],
    }


def _render_text(report: dict) -> str:
    summary = report["summary"]
    lines = [
        f"{TOOL_NAME} {__version__}",
        f"Repository: {report['repository']}",
        f"Detected ecosystems: {', '.join(report['ecosystems']) or 'Not detected'}",
        "",
    ]
    for item in report["checks"]:
        state = "PASS" if item["passed"] else "MISSING"
        evidence = f" — {', '.join(item['evidence'])}" if item["evidence"] else ""
        lines.append(f"[{state:7}] {item['name']}{evidence}")
    lines.extend([
        "",
        f"Score: {summary['score']}/100 ({summary['grade']}) — {summary['passed']}/{summary['total']} checks passed",
        "Note: presence checks are not a code-quality or security certification.",
    ])
    return "\n".join(lines)


def _render_markdown(report: dict) -> str:
    summary = report["summary"]
    lines = [
        f"# {TOOL_NAME} report", "",
        f"- Repository: {report['repository']}",
        f"- Score: {summary['score']}/100 ({summary['grade']})",
        f"- Checks passed: {summary['passed']}/{summary['total']}",
        f"- Detected ecosystems: {', '.join(report['ecosystems']) or 'Not detected'}",
        "", "| Check | Status | Evidence |", "|---|---|---|",
    ]
    for item in report["checks"]:
        status = "PASS" if item["passed"] else "MISSING"
        evidence = ", ".join(item["evidence"]) or "—"
        lines.append(f"| {item['name']} | {status} | {evidence} |")
    lines.extend(["", "> This report checks for files and folders only. It is not a code-quality, licence, or security certification."])
    return "\n".join(lines)


def _render_github_actions(report: dict) -> str:
    summary = report["summary"]
    print(f"::notice title=Repo Quality Kit::Score {summary['score']}/100 ({summary['grade']})")
    for item in report["checks"]:
        if not item["passed"]:
            print(f"::warning title=Repo Quality Kit::{item['name']} is missing")

    output_file = os.environ.get("GITHUB_OUTPUT")
    if output_file:
        values = {
            "score": summary["score"], "grade": summary["grade"],
            "passed": summary["passed"], "total": summary["total"],
            "ecosystems": ", ".join(report["ecosystems"]),
        }
        with open(output_file, "a", encoding="utf-8", newline="\n") as stream:
            for key, value in values.items():
                stream.write(f"{key}={str(value).replace(chr(10), ' ').replace(chr(13), ' ')}\n")
    return _render_text(report)


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="repoquality",
        description="Check repository readiness signals across popular development ecosystems.",
        epilog="Presence checks are indicators only; they are not a quality or security certification.",
    )
    parser.add_argument("path", nargs="?", default=".", help="Repository directory (default: current directory).")
    parser.add_argument("--format", choices=("text", "json", "markdown", "github-actions"), default="text")
    parser.add_argument("--json", action="store_true", help="Shortcut for --format json.")
    parser.add_argument("--no-fail", action="store_true", help="Return success even when checks are missing.")
    parser.add_argument("--min-score", type=int, choices=range(0, 101), metavar="0..100", help="Fail if the score is below this percentage.")
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    args = parser.parse_args(argv)

    try:
        report = audit_repository(args.path)
    except (OSError, RuntimeError, ValueError) as exc:
        print(f"repoquality: {exc}", file=sys.stderr)
        return 2

    output_format = "json" if args.json else args.format
    if output_format == "json":
        rendered = json.dumps(report, indent=2, ensure_ascii=False)
    elif output_format == "markdown":
        rendered = _render_markdown(report)
    elif output_format == "github-actions":
        rendered = _render_github_actions(report)
    else:
        rendered = _render_text(report)
    print(rendered)

    score = report["summary"]["score"]
    below_threshold = args.min_score is not None and score < args.min_score
    has_missing_checks = report["summary"]["passed"] != report["summary"]["total"]

    # --no-fail is an explicit override. When --min-score is supplied, use
    # that threshold as the readiness policy instead of requiring every
    # presence check to pass. Without a threshold, keep strict default mode.
    if args.no_fail:
        return 0
    if args.min_score is not None:
        return 1 if below_threshold else 0
    return 1 if has_missing_checks else 0


if __name__ == "__main__":
    raise SystemExit(main())
