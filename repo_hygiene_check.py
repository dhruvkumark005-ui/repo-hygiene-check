"""Check a project for a small set of repository hygiene essentials."""

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Sequence


@dataclass(frozen=True)
class Check:
    name: str
    paths: tuple[str, ...]
    kind: str = "file"


CHECKS = (
    Check("README documentation", ("README.md", "README.rst", "README")),
    Check("Open-source licence", ("LICENSE", "LICENSE.md", "LICENSE.txt", "COPYING")),
    Check("Git ignore rules", (".gitignore",)),
    Check("Project configuration", ("pyproject.toml", "package.json", "Cargo.toml", "go.mod")),
    Check("Test directory", ("tests", "test"), kind="directory"),
    Check("GitHub Actions workflow", (".github/workflows",), kind="workflow"),
)


def _find_match(root: Path, check: Check) -> str | None:
    """Return the first matching relative path, or None."""
    for relative in check.paths:
        candidate = root / relative

        if check.kind == "directory" and candidate.is_dir():
            return relative

        if check.kind == "file" and candidate.is_file():
            return relative

        if check.kind == "workflow" and candidate.is_dir():
            if any(
                item.is_file() and item.suffix.lower() in {".yml", ".yaml"}
                for item in candidate.iterdir()
            ):
                return relative

    return None


def audit_repository(root: Path) -> dict:
    """Inspect root and return a JSON-serializable audit report."""
    root = root.expanduser().resolve()

    if not root.exists():
        raise ValueError(f"Path does not exist: {root}")
    if not root.is_dir():
        raise ValueError(f"Path is not a directory: {root}")

    results = []
    for check in CHECKS:
        match = _find_match(root, check)
        results.append(
            {
                "name": check.name,
                "passed": match is not None,
                "found": match,
            }
        )

    passed = sum(item["passed"] for item in results)
    return {
        "repository": str(root),
        "passed": passed,
        "total": len(results),
        "checks": results,
    }


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Check a project for common repository hygiene essentials."
    )
    parser.add_argument(
        "path",
        nargs="?",
        default=".",
        help="Project directory to inspect (default: current directory).",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Print a machine-readable JSON report.",
    )
    args = parser.parse_args(argv)

    try:
        report = audit_repository(Path(args.path))
    except (OSError, ValueError) as exc:
        print(f"repo-hygiene-check: {exc}", file=sys.stderr)
        return 2

    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print(f"Repository audit: {report['repository']}")
        print()
        for item in report["checks"]:
            status = "PASS" if item["passed"] else "MISSING"
            detail = f" ({item['found']})" if item["found"] else ""
            print(f"[{status}] {item['name']}{detail}")
        print()
        print(f"Result: {report['passed']}/{report['total']} checks passed")

    return 0 if report["passed"] == report["total"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
