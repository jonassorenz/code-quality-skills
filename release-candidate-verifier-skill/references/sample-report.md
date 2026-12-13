# Sample signoff with mixed evidence

Fictional example. The release checklist requires the four outcomes below. Its validator accepts receipts only for the target build and audience.

**NO-GO for build B in production.** Duplicate fulfillment remains open. The physical restore receipt also belongs to build A. First restore sandbox access and repeat the fulfillment check on B. The restore check can proceed independently.

| Requirement | Outcome | Evidence and next action |
|---|---|---|
| ACCESS-1 · returning sign-in | Passed | Browser run B-12 reopened the correct saved account after restart. |
| ORDER-2 · one fulfillment after retry | Failed, retest blocked | Incident I-7 recorded duplicate delivery. Unit run B-14 passed. Sandbox replay B-15 stopped before execution. Reconcile the prior operation, then repeat with an isolated order and verify one downstream receipt. |
| RESTORE-3 · physical restore | Blocked | Device receipt A-09 targets another build. Device QA must repeat the restore on B and compare saved data. |
| OPS-4 · alert reaches the on-call test sink | Untested | No attempt recorded. Run the approved isolated alert drill. |

The unit result supports the retry logic. Whether B delivers twice remains unknown. No production action was taken.
