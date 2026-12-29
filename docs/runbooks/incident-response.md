# Incident response

- **Triage.** On call confirms the affected path, release, time zone and number of users. Compare HTTP errors, browser probe, worker heartbeat, queue depth, denied requests and recent changes. Assign an incident lead and record decisions in UTC.
- **Contain.** Pause rollout. Restrict the affected route or isolate the project gateway for active leakage. Preserve read access where safe. Revoke affected sessions and rotate exposed credentials through approved channels.
- **Preserve.** Record image IDs, build references, alert timestamps, redacted request and job IDs, ledger snapshots and checksums. Restrict access, record custody and retention, and avoid copying cookies, request bodies or secrets to tickets.
- **Remediate.** Reproduce with synthetic data, fix the boundary, add a regression test and run the security gate. Use the rollback runbook when needed.
- **Recover.** Confirm the browser journey, cross-user isolation, queue capacity and ledger invariants. Reopen gradually and watch for recurrence. Obtain finance sign-off on credit adjustments.
- **Communicate.** The lead coordinates engineering, privacy and support. Share confirmed scope, protective steps and the next update time. Avoid speculation or identifying individuals. Follow applicable notification procedures.
- **Review.** Publish a blameless timeline and track prioritized actions with named owners, acceptance checks and due dates.
