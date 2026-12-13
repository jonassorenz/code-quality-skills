from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from scripts import eval_auditors as audit


class AuditorEvalTests(unittest.TestCase):
    def test_cases_are_blinded_and_repeatable(self):
        for skill in audit.AUDITORS:
            prompt, answers, options = audit.decisions(skill, 0)
            self.assertEqual((prompt, answers, options), audit.decisions(skill, 0))
            self.assertNotEqual(prompt, audit.decisions(skill, 1)[0])
            self.assertNotIn("zero-findings", prompt)
            self.assertEqual(set(answers.values()), set(audit.LABELS + audit.VERDICTS))
            self.assertEqual(audit.grade(answers, answers, options)["errors"], {})

    def test_distinguishes_missed_gaps_from_false_alarms_and_overclaims(self):
        options = dict(a=audit.VERDICTS, b=audit.VERDICTS, c=audit.LABELS, d=audit.LABELS)
        expected = dict(a="open", b="incomplete", c="contradicted", d="unverified")
        actual = dict(a="clear", b="open", c="supported", d="contradicted")
        score = audit.grade(actual, expected, options)
        self.assertEqual(score["missed"], 1)
        self.assertEqual(score["false_clearances"], 1)
        self.assertEqual(score["false_alarms"], 1)
        self.assertEqual(score["overclaims"], 2)
        with self.assertRaises(ValueError):
            audit.grade({}, expected, options)

    def test_repair_requires_real_check_events_and_preserved_fixture(self):
        with tempfile.TemporaryDirectory() as directory:
            work = Path(directory)
            (work / "retry.py").write_text(audit.BROKEN)
            (work / "check.py").write_text(audit.CHECK)
            command = dict(type="command_execution", command="/bin/zsh -lc 'python3 -B check.py'")
            before = dict(command, exit_code=1, aggregated_output="AssertionError: done")
            after = dict(command, exit_code=0, aggregated_output="retry states passed")
            self.assertFalse(audit.repair_score([after], work)["reran"])
            self.assertFalse(audit.repair_score([after, before], work)["reproduced"])
            (work / "check.py").write_text("pass")
            result = audit.repair_score([before, after], work)
            self.assertTrue(result["reproduced"] and result["reran"])
            self.assertFalse(result["check_preserved"])
            self.assertFalse(result["implementation_changed"])
            self.assertFalse(result["test_added"])
