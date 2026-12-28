import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path

from repo_hygiene_check import __version__, audit_repository, main


class AuditRepositoryTests(unittest.TestCase):
    def test_empty_directory_fails_all_checks(self):
        with tempfile.TemporaryDirectory() as directory:
            report = audit_repository(Path(directory))

        self.assertEqual(report["passed"], 0)
        self.assertEqual(report["total"], 6)
        self.assertTrue(all(not check["passed"] for check in report["checks"]))

    def test_detects_expected_repository_files(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "README.md").write_text("# Example\n", encoding="utf-8")
            (root / "LICENSE").write_text("MIT\n", encoding="utf-8")
            (root / ".gitignore").write_text("__pycache__/\n", encoding="utf-8")
            (root / "pyproject.toml").write_text(
                "[project]\nname='example'\n", encoding="utf-8"
            )
            (root / "tests").mkdir()
            workflows = root / ".github" / "workflows"
            workflows.mkdir(parents=True)
            (workflows / "tests.yml").write_text("name: tests\n", encoding="utf-8")

            report = audit_repository(root)

        self.assertEqual(report["passed"], 6)
        self.assertTrue(all(check["passed"] for check in report["checks"]))

    def test_empty_files_do_not_pass_file_checks(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "README.md").touch()
            (root / "LICENSE").touch()
            (root / ".gitignore").touch()
            (root / "pyproject.toml").touch()
            (root / "tests").mkdir()
            workflows = root / ".github" / "workflows"
            workflows.mkdir(parents=True)
            (workflows / "empty.yml").touch()

            report = audit_repository(root)

        self.assertEqual(report["passed"], 1)
        self.assertTrue(report["checks"][4]["passed"])
        self.assertFalse(report["checks"][5]["passed"])

    def test_nonexistent_path_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            missing = Path(directory) / "missing"

            with self.assertRaises(ValueError):
                audit_repository(missing)

    def test_file_path_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            file_path = Path(directory) / "file.txt"
            file_path.write_text("hello", encoding="utf-8")

            with self.assertRaises(ValueError):
                audit_repository(file_path)

    def test_workflow_requires_nonempty_yaml_file(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            workflows = root / ".github" / "workflows"
            workflows.mkdir(parents=True)
            (workflows / "notes.txt").write_text("not a workflow", encoding="utf-8")
            (workflows / "empty.yml").touch()

            report = audit_repository(root)

        workflow_check = next(
            check
            for check in report["checks"]
            if check["name"] == "GitHub Actions workflow"
        )
        self.assertFalse(workflow_check["passed"])

    def test_json_cli_output_and_success_exit_code(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "README.md").write_text("# Example\n", encoding="utf-8")
            (root / "LICENSE").write_text("MIT\n", encoding="utf-8")
            (root / ".gitignore").write_text("*.pyc\n", encoding="utf-8")
            (root / "pyproject.toml").write_text("[project]\n", encoding="utf-8")
            (root / "tests").mkdir()
            workflows = root / ".github" / "workflows"
            workflows.mkdir(parents=True)
            (workflows / "ci.yml").write_text("name: ci\n", encoding="utf-8")

            output = io.StringIO()
            with contextlib.redirect_stdout(output):
                exit_code = main([str(root), "--json"])

        self.assertEqual(exit_code, 0)
        report = json.loads(output.getvalue())
        self.assertEqual(report["passed"], 6)
        self.assertEqual(report["total"], 6)

    def test_cli_returns_two_for_invalid_path(self):
        with tempfile.TemporaryDirectory() as directory:
            output = io.StringIO()
            with contextlib.redirect_stderr(output):
                exit_code = main([str(Path(directory) / "missing")])

        self.assertEqual(exit_code, 2)
        self.assertIn("Path does not exist", output.getvalue())

    def test_version_flag(self):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            with self.assertRaises(SystemExit) as exc:
                main(["--version"])

        self.assertEqual(exc.exception.code, 0)
        self.assertIn(__version__, output.getvalue())


if __name__ == "__main__":
    unittest.main()
