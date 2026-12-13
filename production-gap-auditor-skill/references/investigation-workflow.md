# Investigating production readiness

## Pick the material risks

Determine what is being judged, such as a source revision, release candidate or live environment. Use repository launch and release instructions, user claims, route and job inventories, configuration, recent changes and incidents to map critical journeys to operational dependencies. Compare the build, migrations and flags actually under review. State exclusions and why they matter.

For each major risk, name the reachable trigger, possible harm, expected control and the observation that would distinguish success from failure. Prioritize common paths, irreversible effects, shared state, recent regressions and recovery gaps. A small change to one worker can affect multiple flows. Extend the investigation when evidence reveals that connection.

## Check behavior across boundaries

- Follow a representative request, event or scheduled task to durable state and final feedback. Compare what the UI reports, what the backend commits and what a downstream consumer receives.
- Probe relevant transitions such as partial success, retries, delayed callbacks, permission changes or mixed versions. Check reconciliation, idempotency and user recovery. Verify that monitoring distinguishes a failed operation from valid inactivity.
- For deployment decisions, distinguish build success, artifact identity, deployed revision and real external outcomes. Check migration compatibility, rollback and restore evidence where material. A backup timestamp cannot establish successful recovery.
- Use repository-native diagnostics and targeted searches to fill specific gaps. Trace reachability, compensate for scanner limits, and look for existing guards before promoting a lead.

Keep one coverage record across parallel work. Assign independent surfaces with raw evidence and a bounded question when useful. Combine findings with the same cause while retaining each affected journey. Separate confirmed release blockers from unknowns that prevent a decision. Record which remaining check could change the recommendation.
