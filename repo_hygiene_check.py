"""Check a project for a small set of repository hygiene essentials."""

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Sequence

__version__ = "0.1.0"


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


def _is_nonempty_file(path: Path) -> bool:
    """Return whether path is a readable, non-empty regular file."""
    try:
        return path.is_file() and path.stat().st_size > 0
    except OSError:
        return False


def _find_match(root: Path, check: Check) -> str | None:
    """Return the first matching relative path, or None."""
    for relative in check.paths:
        candidate = root / relative

        if check.kind == "directory" and candidate.is_dir():
            return relative

        if check.kind == "file" and _is_nonempty_file(candidate):
            return relative

        if check.kind == "workflow" and candidate.is_dir():
            try:
                if any(
                    item.suffix.lower() in {".yml", ".yaml"}
                    and _is_nonempty_file(item)
                    for item in candidate.iterdir()
                ):
                    return relative
            except OSError:
                continue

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
    parser.add_argument(
        "--version",
        action="version",
        version=f"%(prog)s {__version__}",
    )
    args = parser.parse_args(argv)

    try:
        report = audit_repository(Path(args.path))
    except (OSError, RuntimeError, ValueError) as exc:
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
