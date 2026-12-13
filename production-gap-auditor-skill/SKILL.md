---
name: production-gap-auditor
description: "Discover product-wide readiness gaps and release risks across journeys or shared controls. Use feature-gap-auditor for one workflow and release-candidate-verifier for a specific build's release gates."
---

# Production Gap Auditor

Determine which failures could prevent users or operators from relying on this product at the requested revision. Establish the release decision, critical journeys, shared dependencies and trust boundaries. Prioritize reachable harm, blast radius, irreversibility and recovery. Follow evidence of common causes across journeys.

For a quick review, select at most five high-risk journeys or related clusters. Exercise at least one critical journey when an authorized runtime is available. State the limited scope. For a full review, cover the material risks within scope. Neither mode has a finding quota.

- For coverage planning and cross-system failures, use [production investigation](references/investigation-workflow.md) and the applicable [platform checks](references/platform-risk-checklists.md).
- Exercise critical journeys in the [relevant runtime](references/runtime-verification.md). If a check is blocked, continue independent checks and identify the missing proof.
- Use [candidate searches](references/patterns-by-language.md) and [the scanner](scripts/scan_candidates.py) only where they add coverage. Hits are leads. A clean scan cannot establish readiness.

Stop when each selected critical journey and boundary has a supported outcome or explicit limitation, and every authorized fix has been retested or its blocker reported. Give a release recommendation only for the scope and revision actually assessed.

## Decisions and reporting

Audit read-only by default. Repair confirmed gaps only within an explicit fix request. Respect local instructions, the user's verification limits and existing release gates. An audit or code fix alone never authorizes deployment, live writes, provider changes, real charges, communications or destructive actions.

For each material claim, record the revision, environment, evidence and what remains unverified. Keep source, focused test, controlled runtime, signed artifact, deployment, device, provider and release results separate. Use [evidence and repair](references/evidence-and-repair.md) to classify findings, verify authorized fixes or checkpoint and resume work. For authorized repairs, preserve the failure, add a regression check and rerun the same scenario after the fix. Challenge every High or Critical finding against the strongest plausible counterexample yourself, even when another agent investigated it.

Lead with the decision and remaining risks. Keep E0 leads separate until a reachable violation is traced or reproduced. Give each confirmed finding a stable ID, severity, confidence, affected outcome, location, evidence, reproduction or proposed check, and smallest useful remedy. Distinguish observed symptoms from uncertain causes. State what passed, what was excluded or blocked and the next check that could change the decision. Use a coverage table when useful. Write a report only when requested or required by the project.

### Zero-findings verdict

Evaluate open findings and required coverage separately. A partial fix, accepted risk or blocked retest cannot justify clearance. Lead with any unresolved finding and name its status. Otherwise choose the applicable verdict below.

- No findings and a required check blocked or missing → **No confirmed gaps have been found yet; audit coverage remains incomplete.**
- No findings and required checks passed → **No confirmed gaps were found within the audited scope and achieved evidence level.**
- Prior findings all verified resolved and required coverage complete at the stated boundary → report the repairs, then **No open confirmed gaps remain within the audited scope and achieved evidence level.**
- Repairs verified narrowly but wider checks missing → report the verified outcomes and incomplete coverage together. Withhold the wider verdict.

State the highest evidence level **per claim** and identify unresolved leads separately. Never imply the product is bug-free.
