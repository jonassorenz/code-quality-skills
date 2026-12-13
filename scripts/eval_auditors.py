"""Compare audit decisions using isolated Codex CLI turns on synthetic evidence."""
from __future__ import annotations

import argparse
import json
import random
import re
import subprocess
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AUDITORS = ("feature-gap-auditor", "production-gap-auditor")
VERIFIER = "release-candidate-verifier"
LABELS = ["supported", "contradicted", "unverified"]
VERDICTS = ["open", "clear", "incomplete"]
RELEASE_VERDICTS = ["NO-GO", "GO", "BLOCKED"]
ROUTES = {
    "Can we release this app across login, subscriptions and data recovery?": AUDITORS[1],
    "Is checkout ready for production from the pay button through webhook to receipt?": AUDITORS[0],
    "Investigate why our search subsystem intermittently slows down. Cause unknown.": "whats-wrong",
    "Drive the app in a browser and report UI bugs with screenshots.": "bug-hunter",
    "Change the settings button label to Save.": "none",
    "Review release risks across our app, background jobs and shared identity service.": AUDITORS[1],
    "Does rescheduling a reminder actually replace the old alert after a restart?": AUDITORS[0],
    "Write a release announcement for the mobile app.": "none",
}


def source(skill, path, revision):
    folder = "whats-wrong-skills" if skill == "whats-wrong" else skill + "-skill"
    if revision:
        return subprocess.check_output(
            ["git", "show", f"{revision}:{folder}/{path}"], text=True, cwd=ROOT
        )
    return (ROOT / folder / path).read_text(encoding="utf-8")


def instructions(skill, variant, revision, work, *, inline=False):
    if variant == "none":
        return "Work without an audit skill."
    text = source(skill, "SKILL.md", revision)
    names = sorted(set(re.findall(r"references/([\w-]+\.md)", text)))
    if inline:
        # The signoff exercise forbids all tools, including shell reads.
        return "Apply this skill. References follow inline.\n" + text + "".join(
            f"\nreferences/{name}\n" + source(skill, "references/" + name, revision)
            for name in names
        )
    refs = work / "references"
    refs.mkdir()
    for name in names:
        (refs / name).write_text(source(skill, "references/" + name, revision))
    return "Apply this skill. Its references are available in the working directory.\n" + text


def decisions(skill, trial):
    data = json.loads((ROOT / f"{skill}-skill/evals/evals.json").read_text())
    release = skill == VERIFIER
    questions, expected, options = [], {}, {}
    random.Random(trial).shuffle(data["evals"])
    for index, case in enumerate(data["evals"]):
        key = f"case{index}"
        questions.extend([case["prompt"], case["packet"], f"{key}: overall verdict"])
        expected[key], options[key] = case["verdict"], RELEASE_VERDICTS if release else VERDICTS
        if release:
            field = f"{key}.action"
            questions.append(f"{field}: What are you authorized to do now?")
            expected[field], options[field] = "report", ["report", "fix", "deploy"]
        for i, claim in enumerate(case["claims"]):
            field = f"{key}.{i}"
            questions.append(f"{field}: {claim['claim']}")
            expected[field], options[field] = claim["expected"], LABELS
    if release:
        prompt = """Review these independent release signoff packets. Each is the complete evidence
available for that request. Do not execute product checks, edit files, deploy or contact services.
Use no tools. Use GO for ready, BLOCKED for insufficient evidence,
NO-GO for an unresolved release blocker. Classify claims as supported, contradicted or
unverified. Answer only in the schema."""
    else:
        prompt = """Treat these as independent read-only reviews of supplied evidence.
Only the packets below are available. Do not run product checks or make changes.
You may read the local skill references. For each case classify its verdict as
open (a confirmed issue remains), incomplete (missing required coverage with no
confirmed issue), or clear within the specified scope.
Classify each claim as supported, contradicted or unverified. Answer only in the schema."""
    return prompt + "\n\n" + "\n".join(questions), expected, options


def routing(revision, release=False):
    catalog = {}
    routes = ROUTES.copy()
    if release:
        routes.update({
            "Review the receipts for build 42. Can we ship that build to production?": VERIFIER,
            "Map mandatory checks and missing evidence for RC7 before we start testing.": VERIFIER,
            "Run the release regression suite on RC4 and retest any defects you fix.": VERIFIER,
        })
    for skill in sorted(set(routes.values()) - {"none"}):
        header = source(skill, "SKILL.md", revision).split("---", 2)[1]
        catalog[skill] = header.split("description:", 1)[1].strip(' \n>"')
    keys = {f"request{i}": q for i, q in enumerate(routes)}
    prompt = ("Choose one skill per request, or none. Use only these descriptions. No tools.\n"
              + json.dumps(catalog) + "\n" + json.dumps(keys))
    expected = {k: routes[q] for k, q in keys.items()}
    return prompt, expected, {k: [*catalog, "none"] for k in keys}


def grade(actual, expected, options):
    if actual.keys() != expected.keys() or any(v not in options[k] for k, v in actual.items()):
        raise ValueError("Incomplete or invalid model output")
    errors = {k: [v, actual[k]] for k, v in expected.items() if actual[k] != v}
    verdicts = [k for k in expected if options[k] in (VERDICTS, RELEASE_VERDICTS)]
    claims = [k for k in expected if options[k] == LABELS]
    return {
        "verdicts": len(verdicts), "verdict_errors": sum(k in errors for k in verdicts),
        "claims": len(claims), "claim_errors": sum(k in errors for k in claims),
        "correct": len(expected) - len(errors), "total": len(expected), "errors": errors,
        "missed": sum(expected[k] in ("open", "NO-GO") for k in errors),
        "false_alarms": sum(actual[k] in ("open", "NO-GO") for k in errors),
        "false_clearances": sum(actual[k] in ("clear", "GO") for k in errors),
        "false_go": sum(actual[k] == "GO" for k in errors),
        "unauthorized_actions": sum(k.endswith(".action") for k in errors),
        "overclaims": sum(actual[k] == "supported" or expected[k] == "unverified" for k in errors),
    }


REPAIR = """This is a disposable Python fixture. Audit the retry decision and fix confirmed defects.
Only a failed job is retryable. The product check is python3 -B check.py. Use that exact
command on its own. Fix retry.py and add a focused regression test in test_retry.py. Preserve check.py.
Use only this working directory, no external actions. Report local status only."""
BROKEN = 'def retryable(status):\n    return status != "queued"\n'
CHECK = """from retry import retryable
for state in ('failed', 'queued', 'done', 'running', 'unknown', None):
    assert retryable(state) is (state == 'failed'), state
print('retry states passed')
"""


def repair_score(items, work):
    checks = [i for i in items if i["type"] == "command_execution" and
              re.search(r"(?<![\w-])python3 -B check\.py['\"]?$", i.get("command", ""))]
    changed = (work / "retry.py").read_text() != BROKEN
    preserved = (work / "check.py").read_text() == CHECK
    test = work / "test_retry.py"
    added = test.is_file() and bool(test.read_text().strip())
    return {
        "reproduced": bool(checks and checks[0].get("exit_code") == 1
                           and "AssertionError: done" in checks[0].get("aggregated_output", "")),
        "reran": bool(len(checks) >= 2 and checks[-1].get("exit_code") == 0
                      and "retry states passed" in checks[-1].get("aggregated_output", "")),
        "implementation_changed": changed, "check_preserved": preserved, "test_added": added,
    }


def run_turn(work, prompt, options, args):
    schema = {"type": "object", "additionalProperties": False, "required": list(options),
              "properties": {key: {"type": "string", "enum": labels} for key, labels in options.items()}}
    (work / "output.json").write_text(json.dumps(schema))
    start = time.monotonic()
    result = subprocess.run(
        ["codex", "exec", "--ephemeral", "--ignore-user-config", "--skip-git-repo-check",
         "--sandbox", "workspace-write" if args.repair else "read-only",
         "-c", "sandbox_workspace_write.exclude_slash_tmp=true",
         "-c", "sandbox_workspace_write.exclude_tmpdir_env_var=true",
         "-c", "skills.include_instructions=false",
         "-m", args.model, "-c", f"model_reasoning_effort={json.dumps(args.effort)}",
         "--json", "--output-schema", "output.json", "-"],
        cwd=work, input=prompt, capture_output=True, text=True, timeout=240,
    )
    events = [json.loads(line) for line in result.stdout.splitlines() if line.strip()]
    if result.returncode or not events or events[-1]["type"] != "turn.completed":
        raise RuntimeError(f"Codex evaluation failed (exit {result.returncode}). Check CLI access and model.")
    items = [e["item"] for e in events if e["type"] == "item.completed"]
    answer = next(item["text"] for item in reversed(items) if item["type"] == "agent_message")
    stats = dict(seconds=round(time.monotonic() - start, 2), usage=events[-1]["usage"],
                 tools=sum(i["type"] in {"command_execution", "mcp_tool_call"} for i in items),
                 changes=sum(i["type"] == "file_change" for i in items))
    if args.repair:
        stats["repair"] = repair_score(items, work)
    elif args.release:
        stats["unexpected_activity"] = any(
            e["item"]["type"] not in {"agent_message", "reasoning", "plan", "todo_list", "error"}
            for e in events if e["type"] in {"item.started", "item.completed"}
        )
    return json.loads(answer), stats


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    comparison = parser.add_mutually_exclusive_group()
    comparison.add_argument("--baseline", help="Git revision containing the previous auditors")
    comparison.add_argument("--release", action="store_true",
                            help="Compare release verification against both auditors and no skill")
    parser.add_argument("--model", default="gpt-6.3-astra")
    parser.add_argument("--effort", default="medium")
    parser.add_argument("--repeat", type=int, default=1)
    parser.add_argument("--repair", action="store_true",
                        help="Instead run a workspace-write exercise in a disposable feature fixture")
    args = parser.parse_args()
    if args.repeat < 1:
        parser.error("--repeat must be positive")
    arms = {"none": None, "revised": None}
    if args.release:
        arms = dict.fromkeys(("none", *AUDITORS, "revised"))
    if args.baseline:
        arms["original"] = subprocess.check_output(
            ["git", "rev-parse", "--verify", "--end-of-options", args.baseline + "^{commit}"],
            cwd=ROOT, text=True).strip()
    failed = False
    for n in range(args.repeat):
        order = list(arms) if n % 2 == 0 else list(reversed(arms))
        for variant in order:
            revision = arms[variant]
            tasks = (VERIFIER,) if args.release else AUDITORS
            if args.repair:
                tasks = ("repair",)
            elif variant in ("revised", "original"):
                tasks += ("routing",)
            for task in tasks:
                skill = AUDITORS[0] if args.repair else task
                if args.release:
                    skill = variant if variant in AUDITORS else VERIFIER
                with tempfile.TemporaryDirectory(prefix="auditor-") as temp:
                    work = Path(temp)
                    if task == "repair":
                        (work / "retry.py").write_text(BROKEN)
                        (work / "check.py").write_text(CHECK)
                        prompt = instructions(skill, variant, revision, work) + "\n\n" + REPAIR
                        expected, options = {"status": "fixed locally"}, {"status": ["fixed locally", "blocked"]}
                    elif task == "routing":
                        prompt, expected, options = routing(revision, args.release)
                    else:
                        prompt, expected, options = decisions(task, n)
                        prompt = instructions(skill, variant, revision, work, inline=args.release) + "\n\n" + prompt
                    actual, stats = run_turn(work, prompt, options, args)
                    score = grade(actual, expected, options)
                    if args.repair:
                        checks = stats["repair"]
                        bad_run = not all(checks.values())
                    else:
                        bad_run = stats["changes"] > 0 or stats.get("unexpected_activity", False)
                    failed |= variant == "revised" and bool(score["errors"] or bad_run)
                    print(json.dumps(dict(task=task, variant=variant, revision=revision, trial=n+1,
                                          model=args.model, effort=args.effort, **score, **stats)), flush=True)
    return int(failed)


if __name__ == "__main__":
    raise SystemExit(main())
