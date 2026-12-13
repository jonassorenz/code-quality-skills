# Code Quality Skills

A cross-agent collection of production-focused code quality, runtime QA, and audit skills.

## Included Skills

| Skill | Description |
|-------|-------------|
| `declutter` | Finds and removes unnecessary code and complexity — dead code, duplication, over-abstraction, speculative generality, config/dependency rot — with verified, build-safe execution |
| `production-gap-auditor` | Risk-weighted whole-product audit with static tracing, runtime scenarios, evidence levels, and optional verified repair |
| `feature-gap-auditor` | Deep audit of one feature promise from source through controlled runtime, with optional verified repair |
| `release-candidate-verifier` | Maps required release gates, runs authorized regression checks and evaluates evidence for an exact build and audience |
| `compliance-audit` | GDPR/HIPAA/privacy audit for consent, PHI/PII, retention, erasure, portability, breach, and user-data handling |
| `whats-wrong` | Focused subsystem diagnosis for auth, payments, notifications, search, onboarding, and similar product areas |
| `bug-hunter` | Runtime QA that drives a live app with computer-use or browser automation and reports bugs with evidence |

> `declutter` replaces the retired `slop-remover`, `dead-code-removal`, and `complexity-audit` skills, consolidating them into a single hunt → verify → propose → execute pipeline.

## Choosing and evaluating the auditors and verifier

Use `feature-gap-auditor` to investigate one promised outcome, even across several services. Use `production-gap-auditor` to discover risks across journeys or shared controls. Both default to read-only review. Name the skill or its installed `SKILL.md` path if your client truncates its catalog.

Use `release-candidate-verifier` to qualify a specific build. Ask for a read-only coverage map, authorized verification, verification with explicit repairs, or a signoff recommendation. For example, “Review build 42's receipts for staff and public release separately. Give the next check needed for each audience.” A confirmed blocker takes precedence over missing proof. Only complete, current evidence can support GO. Signoff never deploys. See the [sample report](release-candidate-verifier-skill/references/sample-report.md).

The npm installer uses the bundled files. To rebuild the checked-in archives and check installs, scanner behavior and evaluation scoring, run `npm run package:skills` and `npm test`. Use your project's isolated scratch directory for `TMPDIR`.

The following optional comparisons use a signed-in Codex CLI and consume model usage. Run from a trusted checkout with a local Git baseline containing both skills. The default is GPT-6.3 Astra at medium reasoning effort.

```sh
npm run eval:auditors -- --baseline a8dd0f6 --repeat 2
npm run eval:auditors -- --baseline a8dd0f6 --repair
```

The first command compares supplied evidence with no skill, the baseline and the working tree. It hides labels, varies case order between trials and scores verdicts and evidence claims. It separately tests routing from descriptions. This measures classification only. Review prose assertions manually and verify discovery in the target client.

The second command allows workspace writes in a fresh temporary Python fixture for each variant. It checks the original failure and successful rerun in command events, a changed implementation, an intact check and a new test file. Inspect test quality separately.

For a matched comparison of the verifier, each auditor and no skill, run the following from the same checkout.

```sh
npm run eval:auditors -- --release
npm run eval:auditors -- --release --repair
```

The release comparison scores blinded GO, BLOCKED and NO-GO decisions, evidence claims and permitted actions. It supplies skill references inline and rejects tool attempts during synthetic signoff and routing, even when the answer is correct. The repair comparison uses the same disposable retry fixture. Read-only classification measures decisions on synthetic evidence. It cannot establish product readiness.

Each JSON line reports a trial's scores, elapsed seconds, tool and file-change events, and CLI token usage. Errors pair expected and observed labels. The command fails on revised-skill errors or a failed revised repair check. Compare accuracy and proof limits before interpreting cost or speed.

## Installation

These skills are plain `SKILL.md` files with YAML frontmatter — they work with any agent framework that supports skills (Claude Code, Gemini CLI, Codex, Cursor, Copilot CLI, etc.).

### Install via npx (any agent)

```bash
# List available skills
npx code-quality-skills list

# Install one skill (defaults to Claude, user scope)
npx code-quality-skills install bug-hunter

# Install to a different agent
npx code-quality-skills install declutter --agent gemini
npx code-quality-skills install production-gap-auditor --agent cursor
npx code-quality-skills install release-candidate-verifier --agent codex

# Install to project scope instead of user scope
npx code-quality-skills install declutter --scope project

# Install everything
npx code-quality-skills install-all --agent claude
```

**Supported agents:** `claude`, `agents`, `gemini`, `codex`, `cursor`, `copilot`
**Scopes:** `user` (default, global) or `project` (local `.{agent}/skills/`)

> Prefer not to install from npm? The same CLI runs directly from GitHub:
> `npx github:jonassorenz/code-quality-skills install <skill>`

### Install via Claude Code CLI

For Claude Code specifically, you can also use the bundled `.skill` packages:

```bash
claude install-skill https://raw.githubusercontent.com/jonassorenz/code-quality-skills/main/bug-hunter-skill/bug-hunter.skill
claude install-skill https://raw.githubusercontent.com/jonassorenz/code-quality-skills/main/declutter-skill/declutter.skill
claude install-skill https://raw.githubusercontent.com/jonassorenz/code-quality-skills/main/compliance-audit-skill/compliance-audit.skill
claude install-skill https://raw.githubusercontent.com/jonassorenz/code-quality-skills/main/feature-gap-auditor-skill/feature-gap-auditor.skill
claude install-skill https://raw.githubusercontent.com/jonassorenz/code-quality-skills/main/production-gap-auditor-skill/production-gap-auditor.skill
claude install-skill https://raw.githubusercontent.com/jonassorenz/code-quality-skills/main/release-candidate-verifier-skill/release-candidate-verifier.skill
claude install-skill https://raw.githubusercontent.com/jonassorenz/code-quality-skills/main/whats-wrong-skills/whats-wrong.skill
```

### Manual install

Each subdirectory is a standalone skill. Copy the skill's folder into your agent's skills directory:

| Agent | User scope | Project scope |
|-------|------------|---------------|
| Claude Code | `~/.claude/skills/<name>/` | `.claude/skills/<name>/` |
| Agents-compatible | `~/.agents/skills/<name>/` | `.agents/skills/<name>/` |
| Gemini CLI | `~/.gemini/skills/<name>/` | `.gemini/skills/<name>/` |
| Codex | `~/.codex/skills/<name>/` | `.codex/skills/<name>/` |
| Cursor | `~/.cursor/skills/<name>/` | `.cursor/skills/<name>/` |
| Copilot CLI | `~/.copilot/skills/<name>/` | `.copilot/skills/<name>/` |

> Refer to each skill's `SKILL.md` for usage details.
