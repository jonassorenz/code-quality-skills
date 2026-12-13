---
name: feature-gap-auditor
description: "Audit whether one feature, calculation or workflow delivers its promised outcome, even across services. Use for that capability's readiness. Route formal build signoff to release-candidate-verifier."
---

# Feature Gap Auditor

Identify the user's intended outcome, its source and the smallest scenario that would falsify it. Stay with that outcome and its direct dependencies. Product-wide readiness belongs to `production-gap-auditor`.

Trace the important value from input through the authoritative state to what users actually receive. Check where a plausible result could still be wrong, stale or misleading. Follow new evidence into adjacent layers only when it affects this promise.

- For multi-step investigations, use [feature investigation](references/investigation-workflow.md) to choose checks and reconcile conflicting contracts.
- For permissions, regulated relationships, provenance or generated output, use [domain contracts](references/domain-contracts.md).
- For observable behavior, exercise the [relevant runtime](references/runtime-verification.md) when authorized and available. If blocked, continue independent checks and state the missing proof.

Stop when each material promise has a supported outcome or an explicit limitation, and every authorized fix has been retested or its blocker reported.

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
