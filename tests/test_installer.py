from __future__ import annotations

import json
import os
import subprocess
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile


REPO_ROOT = Path(__file__).resolve().parent.parent
CLI = REPO_ROOT / "bin" / "cli.js"


class InstallerTests(unittest.TestCase):
    def install(self, working_directory: Path, skill: str) -> None:
        result = subprocess.run(
            [
                "node",
                str(CLI),
                "install",
                skill,
                "--agent",
                "agents",
                "--scope",
                "project",
            ],
            cwd=working_directory,
            check=True,
            capture_output=True,
            text=True,
        )
        target = working_directory / ".agents" / "skills" / skill
        self.assertIn(str(target), result.stdout)

    def test_clean_install_and_upgrade_match_auditor_archives(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            for skill in ("feature-gap-auditor", "production-gap-auditor", "release-candidate-verifier"):
                archive = REPO_ROOT / f"{skill}-skill" / f"{skill}.skill"
                with ZipFile(archive) as package:
                    expected = {
                        name: package.read(name)
                        for name in package.namelist() if not name.endswith("/")
                    }
                target = Path(temp) / ".agents" / "skills" / skill
                for mode in ("clean", "upgrade"):
                    with self.subTest(skill=skill, mode=mode):
                        if mode == "upgrade":
                            (target / "SKILL.md").write_text("old")
                            if skill != "release-candidate-verifier":
                                (target / "README.md").write_text("legacy")
                            (target / "references/runtime-verification.md").unlink()
                            for script in target.glob("scripts/*.py"):
                                script.chmod(0o644)
                        self.install(Path(temp), skill)
                        installed = {
                            file.relative_to(target.parent).as_posix(): file.read_bytes()
                            for file in target.rglob("*") if file.is_file()
                        }
                        self.assertEqual(installed.keys(), expected.keys())
                        for name, content in expected.items():
                            self.assertEqual(installed[name], content, name)
                            if "/scripts/" in name:
                                self.assertTrue(os.access(target.parent / name, os.X_OK))

    def test_verifier_preserves_local_notes_on_upgrade(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            skill = "release-candidate-verifier"
            target = Path(temp) / ".agents" / "skills" / skill
            target.mkdir(parents=True)
            notes = target / "README.md"
            notes.write_text("Local release requirements")
            self.install(Path(temp), skill)
            self.assertEqual(notes.read_text(), "Local release requirements")

    def test_npm_bundles_all_installable_files(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            result = subprocess.run(
                ["npm", "pack", "--dry-run", "--offline", "--ignore-scripts",
                 "--json", "--cache", str(Path(temp) / "cache")],
                cwd=REPO_ROOT,
                check=True,
                capture_output=True,
                text=True,
            )
            packed = {item["path"] for item in json.loads(result.stdout)[0]["files"]}
            subprocess.run(
                ["node", str(CLI), "install-all", "--agent", "codex", "--scope", "project"],
                cwd=temp,
                check=True,
                capture_output=True,
            )
            expected = {"bin/cli.js", "package.json", "README.md"}
            for folder in REPO_ROOT.glob("*-skill*"):
                skill = folder.name.rsplit("-skill", 1)[0]
                target = Path(temp) / ".codex" / "skills" / skill
                self.assertTrue((target / "SKILL.md").is_file(), skill)
                for file in target.rglob("*"):
                    if file.is_file():
                        expected.add(f"{folder.name}/{file.relative_to(target).as_posix()}")
            self.assertEqual(packed, expected)


if __name__ == "__main__":
    unittest.main()
