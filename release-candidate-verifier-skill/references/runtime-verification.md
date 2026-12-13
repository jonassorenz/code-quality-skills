# Execution, repair and resume

## Select a safe check

Read the repository's run instructions first. Honor its disk, isolation, teardown and evidence rules. Prefer existing harnesses. Identify the actual endpoint, account, seed, reset method and side effects before a write. Use disposable fixtures in the authorized environment. Stop the affected path if isolation, authority or recovery is unclear. Continue independent checks.

Prioritize failures with the highest impact and prerequisites that unblock other checks. Schedule short-lived receipts near the decision. For each journey, define the starting state, action and outcome before running it. Choose the narrowest runtime that can demonstrate that outcome.

| Required outcome | What to observe |
|---|---|
| A user completes a workflow | Exercise the supported UI with the correct role. Reload or start a new session and read back the saved result from its authoritative source. Check denied access and account changes where relevant. |
| A retry has one durable effect | Correlate the request with persisted records, queued work and the final consumer. In an isolated fixture interrupt or repeat the action and check for duplicates and stale state. |
| A device delivers or restores state | Use the required build and platform. Check restart, offline reconciliation, permissions and account switching where applicable. Record whether an actual device or simulator ran. |
| An external service completes an action | Match the app operation to the provider receipt and final reconciled state. A queued request, simulated callback or success banner proves only that stage. |
| Data can be recovered | Use the approved isolated restore drill and check content or invariants against the expected source. Never restore over live data. |

Record the actual command or interaction, time, assertions executed, expected and observed state, substitutes and redacted receipt. Distinguish an application failure from a missing prerequisite or broken runner. For flakiness, retain every attempt and investigate the disagreement under the project's retry policy. Reconcile uncertain external outcomes before any authorized retry. Never replay a real transaction just to obtain cleaner evidence.

## Repair and retest

With a fix request, preserve a minimal failing scenario and add a regression check. Make the smallest change at the cause. Rerun the same scenario from equivalent state and check affected neighbors. Keep the before and after results. A partial repair leaves the remaining failures visible. Require the original qualifying boundary to close a known blocker. If a build or deployment is needed, state that explicitly.

## Checkpoint and resume

For long runs, save a small redacted checkpoint in the project's approved evidence location. Reuse its format. Include target identity, audience, requirement IDs and sources, status per row, receipt links and expiry, open defects, pending side effects, owned resources and the next safe check. Omit credentials and customer records.

On resume, compare the current target and policy with the checkpoint. Carry forward unresolved defects. Reconcile pending actions before restarting. Invalidate stale or affected results after changes to source, build, deployment, flags, environment or requirements. Reuse only what the project's rules still accept. Never relabel old receipts. Retain small permitted evidence and clean up only resources this run owns, including on interruption.
