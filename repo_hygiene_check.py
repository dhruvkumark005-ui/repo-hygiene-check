"""Backward-compatible import and command alias for Repo Quality Kit."""
from repo_quality_kit import __version__, audit_repository, main

__all__ = ["__version__", "audit_repository", "main"]

if __name__ == "__main__":
    raise SystemExit(main())
