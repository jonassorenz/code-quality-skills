# Runtime verification

## Choose the smallest faithful environment

Follow repository instructions and required gates. Confirm the running revision, build, configuration, flags and account state. Use disposable fixtures and confirm sandbox routing before exercising integrations. Real provider activity requires explicit authorization. Establish a reset strategy before interaction. Never create real charges, outbound messages, production writes, deployments or destructive side effects without specific authorization. Treat ambiguous provider outcomes as unknown and reconcile them before any authorized retry.

| Claim | Useful observation |
| --- | --- |
| Web | Use the project harness or controlled browser. Compare visible and accessible state, navigation, refresh and network results. |
| Mobile or desktop | Use a simulator, emulator or installed build for lifecycle and persistence. Use a physical device for device-only behavior. |
| CLI | Run the appropriate command or built artifact against an isolated fixture. Inspect outputs, exit status and partial writes. |
| API | Call the actual controlled service. Compare responses, logs and persisted state. |
| Worker or webhook | Use replay-safe fixtures. Check acknowledgment, durable effects, delayed work and retries. |
| Provider | Distinguish mock, sandbox, live acceptance and final receipt. Never infer an external outcome from a local callback. |

A UI driver such as `bug-hunter` can assist with exploration. Keep ownership of the contract, evidence and verification.

## Choose scenarios by risk

Start from known state. Exercise the promised outcome and the plausible transitions that could invalidate it. Adapt coverage to observed failures. In quick mode narrow the scope while retaining the proof required for each claim.

- Inputs and time — first use, empty or partial data, invalid values, boundaries, locale, timezone, DST, clock skew and delayed jobs.
- State and identity — reload, restart, upgrade, backgrounding, sign-out, account switch, permission revocation, role or entitlement change and stale caches.
- Dependencies — slow, malformed, offline or failed responses, cancellation, rollback, partial writes, recovery and reconciliation.
- Repetition — concurrent sessions, double submission, retries, duplicate callbacks and out-of-order events.
- Presentation — direct routes, back navigation, keyboard, focus, accessible names, scaling, theme and layout changes when relevant.

## Keep repeatable evidence

Record scenario ID, setup, exact action or command, expected and observed results, artifact or trace, and cleanup. Mark each required case passed, failed, blocked or unverified. State why excluded cases are out of scope. If a driver, credential or device is missing, name the missing proof and continue independent work. An unexecuted scenario is never a pass.

Use the smallest redacted evidence that resolves the question. Pair screenshots with semantic state for UI claims. For timing or transient failures, correlate timestamps in a short authorized recording with logs or events. Exclude sensitive identifiers, secrets and unrelated data. Reset disposable state between scenarios.
