import contextlib
import io
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from repo_quality_kit import __version__, audit_repository, main


class RepoQualityKitTests(unittest.TestCase):
    def make_complete_repo(self, root: Path) -> None:
        files = {
            "README.md": "# Example\n",
            "LICENSE": "MIT License\n",
            ".gitignore": "__pycache__/\n",
            "pyproject.toml": "[project]\nname='example'\n",
            "CONTRIBUTING.md": "# Contributing\n",
            "SECURITY.md": "# Security\n",
            "CHANGELOG.md": "# Changelog\n",
            "CODE_OF_CONDUCT.md": "# Code of Conduct\n",
            ".github/workflows/ci.yml": "name: ci\n",
        }
        for name, content in files.items():
            file_path = root / name
            file_path.parent.mkdir(parents=True, exist_ok=True)
            file_path.write_text(content, encoding="utf-8")
        (root / "tests").mkdir()

    def test_empty_directory_has_zero_score(self):
        with tempfile.TemporaryDirectory() as directory:
            report = audit_repository(directory)
        self.assertEqual(report["summary"]["passed"], 0)
        self.assertEqual(report["summary"]["score"], 0)
        self.assertEqual(report["summary"]["total"], 10)

    def test_complete_python_project_passes_all_checks(self):
        with tempfile.TemporaryDirectory() as directory:
            self.make_complete_repo(Path(directory))
            report = audit_repository(directory)
        self.assertEqual(report["summary"]["passed"], 10)
        self.assertEqual(report["summary"]["score"], 100)
        self.assertEqual(report["ecosystems"], ["Python"])

    def test_detects_multiple_ecosystems_and_dotnet_glob(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "package.json").write_text("{}", encoding="utf-8")
            (root / "Example.csproj").write_text("<Project />", encoding="utf-8")
            report = audit_repository(root)
        self.assertIn("JavaScript / TypeScript", report["ecosystems"])
        self.assertIn(".NET", report["ecosystems"])

    def test_detects_gitlab_ci(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / ".gitlab-ci.yml").write_text("stages: []\n", encoding="utf-8")
            report = audit_repository(root)
        ci = next(item for item in report["checks"] if item["key"] == "ci")
        self.assertTrue(ci["passed"])
        self.assertEqual(ci["evidence"], [".gitlab-ci.yml"])

    def test_empty_manifest_does_not_pass(self):
        with tempfile.TemporaryDirectory() as directory:
            (Path(directory) / "package.json").touch()
            report = audit_repository(directory)
        self.assertEqual(report["ecosystems"], [])

    def test_missing_path_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaises(ValueError):
                audit_repository(Path(directory) / "missing")

    def test_file_path_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            file_path = Path(directory) / "README.md"
            file_path.write_text("# Not a directory", encoding="utf-8")
            with self.assertRaises(ValueError):
                audit_repository(file_path)

    def test_json_output_and_exit_code(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.make_complete_repo(root)
            output = io.StringIO()
            with contextlib.redirect_stdout(output):
                code = main([str(root), "--format", "json"])
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(output.getvalue())["summary"]["score"], 100)

    def test_legacy_json_flag(self):
        with tempfile.TemporaryDirectory() as directory:
            output = io.StringIO()
            with contextlib.redirect_stdout(output):
                code = main([directory, "--json", "--no-fail"])
        self.assertEqual(code, 0)
        self.assertIsInstance(json.loads(output.getvalue()), dict)

    def test_markdown_output(self):
        with tempfile.TemporaryDirectory() as directory:
            output = io.StringIO()
            with contextlib.redirect_stdout(output):
                main([directory, "--format", "markdown", "--no-fail"])
        self.assertIn("| Check | Status | Evidence |", output.getvalue())

    def test_github_actions_writes_outputs(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.make_complete_repo(root)
            output_file = root / "github-output.txt"
            output = io.StringIO()
            with patch.dict(os.environ, {"GITHUB_OUTPUT": str(output_file)}):
                with contextlib.redirect_stdout(output):
                    code = main([str(root), "--format", "github-actions"])
            written = output_file.read_text(encoding="utf-8")
        self.assertEqual(code, 0)
        self.assertIn("score=100", written)
        self.assertIn("grade=A", written)

    def test_missing_checks_fail_by_default_but_can_be_nonfatal(self):
        with tempfile.TemporaryDirectory() as directory:
            output = io.StringIO()
            with contextlib.redirect_stdout(output):
                failing = main([directory])
                passing = main([directory, "--no-fail"])
        self.assertEqual(failing, 1)
        self.assertEqual(passing, 0)

    def test_min_score_uses_threshold_instead_of_strict_all_checks_policy(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.make_complete_repo(root)
            (root / "SECURITY.md").unlink()

            with contextlib.redirect_stdout(io.StringIO()):
                above_threshold = main([str(root), "--min-score", "80"])
                below_threshold = main([str(root), "--min-score", "100"])
                explicit_override = main([str(root), "--min-score", "100", "--no-fail"])

        self.assertEqual(above_threshold, 0)
        self.assertEqual(below_threshold, 1)
        self.assertEqual(explicit_override, 0)

    def test_min_score_rejects_values_outside_percentage_range(self):
        with self.assertRaises(SystemExit) as exc:
            main([".", "--min-score", "101"])
        self.assertEqual(exc.exception.code, 2)

    def test_version_flag(self):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            with self.assertRaises(SystemExit) as exc:
                main(["--version"])
        self.assertEqual(exc.exception.code, 0)
        self.assertIn(__version__, output.getvalue())


if __name__ == "__main__":
    unittest.main()
