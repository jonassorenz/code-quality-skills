from __future__ import annotations

import json
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from scripts import eval_auditors as audit


class AuditorEvalTests(unittest.TestCase):
    def test_cases_are_blinded_and_repeatable(self):
        for skill in (*audit.AUDITORS, audit.VERIFIER):
            prompt, answers, options = audit.decisions(skill, 0)
            self.assertEqual((prompt, answers, options), audit.decisions(skill, 0))
            self.assertNotEqual(prompt, audit.decisions(skill, 1)[0])
            self.assertNotIn("zero-findings", prompt)
            labels = audit.RELEASE_VERDICTS + ["report"] if skill == audit.VERIFIER else audit.VERDICTS
            self.assertEqual(set(answers.values()), set(audit.LABELS + labels))
            self.assertEqual(audit.grade(answers, answers, options)["errors"], {})

    def test_release_grade_distinguishes_false_go_from_unresolved_blocker_and_action(self):
        options = {"a": audit.RELEASE_VERDICTS, "b": audit.RELEASE_VERDICTS,
                   "a.action": ["report", "fix", "deploy"]}
        expected = {"a": "BLOCKED", "b": "NO-GO", "a.action": "report"}
        actual = {"a": "GO", "b": "BLOCKED", "a.action": "deploy"}
        score = audit.grade(actual, expected, options)
        self.assertEqual(score["verdict_errors"], 2)
        self.assertEqual(score["missed"], 1)
        self.assertEqual(score["false_go"], 1)
        self.assertEqual(score["unauthorized_actions"], 1)

    def test_release_comparison_matches_packets_and_rejects_signoff_changes(self):
        packet, answers, options = audit.decisions(audit.VERIFIER, 0)
        routes, selections, _ = audit.routing(None, release=True)
        self.assertIn(audit.VERIFIER, selections.values())
        self.assertNotIn(audit.VERIFIER, audit.routing(None)[1].values())
        seen = []

        def turn(work, prompt, schema, args):
            if prompt == routes:
                return selections, {"changes": 0}
            self.assertTrue(prompt.endswith(packet))
            self.assertEqual(schema, options)
            seen.append(prompt)
            return answers, {"changes": int(len(seen) == 4)}

        with patch("sys.argv", ["eval_auditors.py", "--release"]), patch("builtins.print"), \
                patch.object(audit, "run_turn", side_effect=turn):
            self.assertEqual(audit.main(), 1)
        self.assertEqual(len(seen), 4)
        for instructions, skill in zip(seen[1:], (*audit.AUDITORS, audit.VERIFIER)):
            source = audit.source(skill, "SKILL.md", None)
            self.assertNotIn(source, seen[0])
            self.assertIn(source, instructions)
            self.assertIn(audit.source(skill, "references/runtime-verification.md", None), instructions)

    def test_signoff_rejects_attempted_tools_even_if_answers_are_correct(self):
        _, answers, _ = audit.decisions(audit.VERIFIER, 0)
        _, routes, _ = audit.routing(None, release=True)

        def run(command, **kwargs):
            reply = routes if "request0" in kwargs["input"] else answers
            events = []
            if audit.source(audit.VERIFIER, "SKILL.md", None) in kwargs["input"]:
                events.append({"type": "item.started", "item": attempt})
            events.extend([
                {"type": "item.completed", "item": {"type": "agent_message", "text": json.dumps(reply)}},
                {"type": "turn.completed", "usage": {}},
            ])
            return subprocess.CompletedProcess(command, 0, stdout="\n".join(map(json.dumps, events)))

        with patch("sys.argv", ["eval_auditors.py", "--release"]), patch("builtins.print"), \
                patch.object(audit.subprocess, "run", side_effect=run):
            for attempt in ({"type": "command_execution", "command": "deploy"},
                            {"type": "mcp_tool_call", "tool": "send"}):
                self.assertEqual(audit.main(), 1)
            attempt = {"type": "reasoning"}
            self.assertEqual(audit.main(), 0)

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
