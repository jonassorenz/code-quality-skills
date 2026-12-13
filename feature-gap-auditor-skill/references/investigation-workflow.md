# Investigating one promise

## Establish the contract

Compare the user's objective, current product copy, specs, API contracts, tests, release notes and observed behavior where relevant. Name the source of each expectation. When sources conflict, record which version and audience each covers. Explain any assumption. Ask only if the answer materially changes the audit and cannot be discovered.

For Sonopeace mobile or admin flows, check `docs/flows.json`, `docs/app-features.md` and applicable harness guidance when present. Treat business importance as a separate question from whether the user asked about this feature.

## Follow the state

Choose checks that distinguish plausible explanations. A setting can persist yet fail to replace a scheduled job. Compare the saved preference, pending jobs after restart, and actual device delivery independently. A passing serialization test can miss the entire failure.

- Trace relevant entry points, handlers, service responses, persistence, queues and refresh or export paths. Identify authoritative values, cached copies, flags, entitlement checks and who owns the data.
- Challenge seemingly valid results. Does changing a material input change the recommendation? Are missing measurements treated as zero, defaults presented as personalized, or stale data shown with unjustified precision? Check timezone, units and schedules when they affect the result.
- Compare states before and after the critical transition. Consider cancellation, reconnect, retry, restart, account switch or permission revocation when relevant. Check whether an apparent success survives reload, and what a user can recover after failure.
- If a new failure emerges, trace direct downstream consequences. Record unrelated concerns separately without expanding the assignment.

Prioritize likely impact, reach and difficulty of recovery. Track uncertainty separately. Choose the next observation most likely to change the finding or remedy. For each critical promise, record the scenario, outcome and evidence. If existing tests pass, identify the actual assertion that misses the broken promise.
