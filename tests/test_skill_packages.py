from __future__ import annotations

import posixpath
import re
import unittest
from pathlib import Path
from zipfile import ZipFile


REPO_ROOT = Path(__file__).resolve().parent.parent
SKILLS = {
    "bug-hunter": REPO_ROOT / "bug-hunter-skill",
    "feature-gap-auditor": REPO_ROOT / "feature-gap-auditor-skill",
    "production-gap-auditor": REPO_ROOT / "production-gap-auditor-skill",
    "release-candidate-verifier": REPO_ROOT / "release-candidate-verifier-skill",
    "whats-wrong": REPO_ROOT / "whats-wrong-skills",
}
INCLUDED_ROOTS = {"SKILL.md", "agents", "references", "scripts"}


class SkillPackageTests(unittest.TestCase):
    def test_archives_match_source_files(self) -> None:
        for skill_name, skill_dir in SKILLS.items():
            archive = skill_dir / f"{skill_name}.skill"
            self.assertTrue(archive.exists(), archive)

            expected = {}
            for path in skill_dir.rglob("*"):
                if not path.is_file():
                    continue
                relative = path.relative_to(skill_dir)
                if relative.parts[0] not in INCLUDED_ROOTS:
                    continue
                if "__pycache__" in relative.parts or path.suffix == ".pyc":
                    continue
                expected[f"{skill_name}/{relative.as_posix()}"] = path.read_bytes()

            with ZipFile(archive) as package:
                actual_names = {
                    name for name in package.namelist() if not name.endswith("/")
                }
                self.assertEqual(actual_names, set(expected))
                for name, content in expected.items():
                    self.assertEqual(package.read(name), content, name)
                    if "/scripts/" in name:
                        self.assertTrue((package.getinfo(name).external_attr >> 16) & 0o111)

    def test_auditor_reference_links_resolve_within_each_package(self) -> None:
        for skill in ("feature-gap-auditor", "production-gap-auditor", "release-candidate-verifier"):
            with ZipFile(SKILLS[skill] / f"{skill}.skill") as package:
                for name in package.namelist():
                    if not name.endswith(".md"):
                        continue
                    text = package.read(name).decode("utf-8")
                    for link in re.findall(r"\]\(([^)#]+)(?:#[^)]*)?\)", text):
                        if "://" not in link:
                            target = posixpath.normpath(posixpath.join(posixpath.dirname(name), link))
                            self.assertIn(target, package.namelist(), name)

    def test_auditors_share_the_same_evidence_and_runtime_rules(self) -> None:
        for name in ("evidence-and-repair.md", "runtime-verification.md"):
            feature = SKILLS["feature-gap-auditor"] / "references" / name
            production = SKILLS["production-gap-auditor"] / "references" / name
            self.assertEqual(feature.read_bytes(), production.read_bytes(), name)


if __name__ == "__main__":
    unittest.main()
