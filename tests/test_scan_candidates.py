from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parent.parent
SCANNER = (
    REPO_ROOT
    / "production-gap-auditor-skill"
    / "scripts"
    / "scan_candidates.py"
)


class ScanCandidatesTests(unittest.TestCase):
    def run_scanner(self, root: Path, *extra: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, str(SCANNER), str(root), *extra],
            check=True,
            capture_output=True,
            text=True,
        )

    def test_finds_multiline_candidates_and_excludes_tests(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            source = root / "src"
            tests = root / "tests"
            source.mkdir()
            tests.mkdir()
            (source / "app.ts").write_text(
                """
                // TODO: replace placeholder
                try {
                  run();
                } catch (error) {
                }
                try {
                  await save();
                } catch (error) {
                  console.error(error);
                }
                localStorage.setItem("auth_token", value);
                """,
                encoding="utf-8",
            )
            (tests / "app.test.ts").write_text(
                "// STOPSHIP should be excluded by default\n",
                encoding="utf-8",
            )

            result = self.run_scanner(root, "--format", "jsonl")
            candidates = [json.loads(line) for line in result.stdout.splitlines()]
            rules = {candidate["rule"] for candidate in candidates}
            paths = {candidate["path"] for candidate in candidates}

            self.assertIn("incomplete.marker", rules)
            self.assertIn("silent.empty-catch", rules)
            self.assertIn("silent.log-only-catch", rules)
            self.assertIn("security.client-token-storage", rules)
            self.assertEqual(paths, {"src/app.ts"})

    def test_include_tests_and_limit_are_deterministic(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            tests = root / "tests"
            tests.mkdir()
            (tests / "first.test.ts").write_text("// TODO one\n", encoding="utf-8")
            (tests / "second.test.ts").write_text("// TODO two\n", encoding="utf-8")

            result = self.run_scanner(
                root,
                "--format", "jsonl",
                "--include-tests",
                "--max-per-rule",
                "1",
            )
            self.assertEqual(json.loads(result.stdout)["path"], "tests/first.test.ts")
            self.assertIn("truncated at 1 per rule: incomplete.marker", result.stderr)

    def test_only_reports_truncation_for_an_omitted_distinct_line(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "a.ts").write_text("// TODO FIXME\n" * 100, encoding="utf-8")
            result = self.run_scanner(root)
            self.assertIn("candidate_count=100", result.stdout)
            self.assertNotIn("truncated", result.stderr)

            (root / "z.ts").write_text("// STOPSHIP\n", encoding="utf-8")
            result = self.run_scanner(root)
            self.assertIn("candidate_count=100", result.stdout)
            self.assertIn("truncated at 100 per rule: incomplete.marker", result.stderr)
            self.assertNotIn("truncated", result.stdout)

    def test_skips_links_nested_worktrees_and_unsupported_file_contents(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp) / "app"
            root.mkdir()
            outside = Path(temp) / "other.ts"
            outside.write_text("// TODO sibling\n", encoding="utf-8")
            (root / "link.ts").symlink_to(outside)
            (root / "loop").symlink_to(root, target_is_directory=True)
            (root / "binary.ts").write_bytes(b"\x00TODO")
            (root / "big.ts").write_bytes(b"TODO " + b"x" * (2 * 1024 * 1024))
            for name in ("nested", ".worktrees", "node_modules"):
                folder = root / name
                folder.mkdir()
                (folder / "app.ts").write_text("// TODO\n", encoding="utf-8")
            (root / "nested/.git").write_text("gitdir: elsewhere\n", encoding="utf-8")
            (root / ".git").touch()
            (root / "real.ts").write_text("// TODO\n", encoding="utf-8")

            result = self.run_scanner(root, "--format", "jsonl", "--include-tests")
            self.assertEqual(json.loads(result.stdout)["path"], "real.ts")
            for count in ("symlink=2", "excluded-directory=2", "nested-repository=1",
                          "binary=1", "oversized=1"):
                self.assertIn(count, result.stderr)

            with self.assertRaises(subprocess.CalledProcessError) as failure:
                self.run_scanner(root / "loop")
            self.assertEqual(failure.exception.returncode, 2)

    def test_line_numbers_survive_repeated_hits_and_multiline_matches(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "app.ts").write_text(
                "TODO " * 2000 + "\n\ncatch (err) {\n}\nTODO FIXME\ncatch (e) {}",
                encoding="utf-8",
            )
            result = self.run_scanner(root, "--format", "jsonl")
            rows = [json.loads(line) for line in result.stdout.splitlines()]
            self.assertEqual([row["line"] for row in rows], [1, 3, 5, 6])

    def test_rejects_invalid_root(self) -> None:
        result = subprocess.run(
            [sys.executable, str(SCANNER), "/definitely/missing/audit-root"],
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, 2)
        self.assertIn("scan root is not a directory", result.stderr)

    def test_redacts_credential_shaped_excerpts(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            source = root / "app.ts"
            credential = "sk-" + "abcdefghijklmnopqrstuvwx"
            source.write_text(
                f"// TODO rotate {credential}\n",
                encoding="utf-8",
            )

            result = self.run_scanner(root, "--format", "jsonl")
            self.assertEqual(json.loads(result.stdout)["excerpt"], "")
            self.assertNotIn("rotate", self.run_scanner(root).stdout)
            result = self.run_scanner(root, "--format", "jsonl", "--include-excerpts")
            marker = json.loads(result.stdout)
            self.assertIn("rotate", marker["excerpt"])
            self.assertIn("[REDACTED]", marker["excerpt"])
            self.assertNotIn(credential, marker["excerpt"])


if __name__ == "__main__":
    unittest.main()
