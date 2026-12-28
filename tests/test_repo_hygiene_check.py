import tempfile
import unittest
from pathlib import Path

from repo_hygiene_check import audit_repository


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
            (root / "pyproject.toml").write_text("[project]\nname='example'\n", encoding="utf-8")
            (root / "tests").mkdir()
            workflows = root / ".github" / "workflows"
            workflows.mkdir(parents=True)
            (workflows / "tests.yml").write_text("name: tests\n", encoding="utf-8")

            report = audit_repository(root)

        self.assertEqual(report["passed"], 6)
        self.assertTrue(all(check["passed"] for check in report["checks"]))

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

    def test_workflow_requires_yaml_file(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / ".github" / "workflows").mkdir(parents=True)

            report = audit_repository(root)

        workflow_check = next(
            check for check in report["checks"]
            if check["name"] == "GitHub Actions workflow"
        )
        self.assertFalse(workflow_check["passed"])


if __name__ == "__main__":
    unittest.main()
