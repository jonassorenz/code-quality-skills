# Evidence, findings and repairs

## Attribute proof to a claim

Record the claim, revision or build, environment, relevant account state, observation and artifact. Distinguish supplied evidence from checks you performed. Verify provenance and freshness. A stale receipt can establish historical behavior only. If sources disagree, align versions, flags, fixtures and conditions before choosing a conclusion. Retain unresolved contradictions.

| Level | What the evidence establishes |
| --- | --- |
| E0 signal | A pattern, incomplete trace or hypothesis. Keep it outside confirmed findings. |
| E1 traced | A complete reachable source or configuration path supports or contradicts a stated invariant. Explain what follows from that path. |
| E2 reproduced | A focused test, harness or isolated invocation exercises the case. Identify mocks and bypassed layers. |
| E3 runtime | A controlled app, service or worker exhibits the behavior. Identify the actual runtime and observed state. |
| E4 external | Evidence from a specific external boundary. Label each separately, for example E4 device, E4 provider, E4 signed artifact, E4 deployment or E4 release. |

Record independent outcomes even at the same level. A signed build does not prove deployment. A provider acceptance receipt does not prove delivery. Use E2 only for an executed focused check, even when full app execution is blocked. Only claim UI, lifecycle or delivery behavior actually observed at the appropriate boundary.

## Verify and classify

Confirm a breach only with a reachable trace or reproducible observation at E1 or higher. A demonstrated symptom can be confirmed while its cause remains unknown. Identify the affected path and distinguish observed results from a proposed reproduction. Discard refuted leads or explain relevant counterevidence.

Severity reflects impact. Critical covers material data loss, privacy or security exposure, harmful outcomes, irreversible corruption or loss of a core journey. High covers common wrong, stale, inaccessible or unrecoverable outcomes. Medium covers meaningful edge failures. Low covers minor degradation. State reach or uncertainty. Unknown centrality alone cannot justify Critical.

Confidence reflects certainty. Use high for an unambiguous complete trace or consistent reproductions, medium for limited observations, and low for ambiguous leads. For Critical and High, independently check the path and try to overturn it with a plausible guard, alternative caller, recovery route or contrary observation. State the result, missing proof and a regression check with a decisive expected outcome.

## Authorized repair

Preserve the failing scenario and confirm it before editing. Add the smallest useful failing regression test or executable scenario. Fix the shared cause within scope. Check affected callers, error paths, neighboring scenarios and required project gates. Repeat the original reproduction against the changed revision. Record before and after results, even when a check is blocked. Keep external actions within explicit authorization.

Track each ID as candidate, confirmed, refuted, repair in progress, partially addressed, blocked, fixed locally, runtime-verified locally, deployed unverified, deployed verified or explicitly accepted risk. Keep open regressions and blocked retests visible. A commit alone cannot close a runtime failure.

## Resume longer audits

Keep a compact checkpoint in working context or an already authorized report. Include scope, permissions, source and build identities, covered scenarios, stable IDs, artifact locations, unresolved contradictions, blockers and next decisive check. On resume, recheck identities and permissions. Revisit affected evidence when code, data or environment changed. Preserve prior history without recreating live side effects.
