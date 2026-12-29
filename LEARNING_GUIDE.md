# Explaining Framewell

Use the code while studying. Start at frontend/client.js, follow the route in backend/studio.py and then read backend/worker.py. The key distinction is that accepting a request, doing work and charging an account are separate events.

## Walk a single request

Imagine you start with 10 available credits. The React form retains one key for the current submission. The browser sends a relative request to /api/generate. The gateway inspects it, Nginx forwards it and FastAPI checks the session. The application sets the user's ID inside the SQL transaction and locks that user's row. If this is a new submission with enough credit, it records a pending job, a reservation and a hold. Now 9 credits are available and 1 is held. The UI can reload using the job ID.

The dispatcher notices a due job. Celery delivers its ID through Redis. A worker claims a numbered attempt, releases the database connection and waits. After success, the worker writes a charged event and reduces balance and held together. Available stays at 9. On final failure it releases the hold and available returns to 10. If an old worker wakes up after another attempt started, its attempt number no longer matches.

Read the state transitions in [the credit diagram](docs/architecture/credit-lifecycle.png). Try predicting the two counters before each refresh. Then inspect scripts/reconcile.sql and explain why counting both ledger events and jobs catches more mistakes than checking a nonnegative balance alone.

## Files to open in an interview

|Task|Show|Explain|
|---|---|---|
|1|backend/studio.py, worker.py, test_studio.py|Submit once, inspect the 202 and history, compare a completed receipt with a released hold. Explain duplicate delivery.|
|2|docker-compose.yml, backend/migrations, scripts/setup.py|Draw the networks. Point out which ports are missing. Explain a fresh migration and rollback limits.|
|3|infrastructure/prometheus, probe, dashboard and evidence/monitoring|Open Grafana and the alert screenshot. Explain the browser fault and the measured 100 seconds.|
|4|tests/load/studio.js and evidence/load-tests|Show the first and last CSV rows. Explain why increasing slots helped waiting work.|
|5|docs/reports/postmortem.pdf|Explain the timeline, detectability and why 312 failures need individual reconciliation.|
|6|backend/test_access.py, scripts/security.cjs and docs/security/findings.md|Compare the 220 reads before and 45 reads after. Show what RLS protects and what it cannot.|
|7|.github/workflows/verify.yml and evidence/scans|Follow a failed image scan to the release gate. Compare the initial Debian findings with the scanned Alpine runtime and explain how the secret scan caught setup tokens.|

## Interview practice

### Foundations

1. **What problem does this solve?** The browser can track a slow video simulation without holding an HTTP connection open for the entire job.
2. **Why React?** Form state, login state and changing job cards can share a single dashboard component.
3. **What do Vite and Tailwind do?** Vite bundles the application. Tailwind generates the utility styles used for layout.
4. **Why Nginx?** It serves immutable build assets and proxies relative API requests to a private service.
5. **Why FastAPI?** Typed request models validate the product fields and dependencies centralize identity and transaction scope.
6. **Why PostgreSQL?** It provides the locks, unique constraints, durable records and row policies used by the credit model.
7. **What does SQLAlchemy Core do?** It pools connections, binds values separately from SQL and commits or rolls back a block of operations.
8. **What does Alembic track?** The database revision. Revision 001 creates tables and roles. Revision 002 narrows grants and adds functions.
9. **Why Python 3.12 in containers?** It keeps dependencies independent of the host version. Slim builds a fixed preview and Alpine runs the app without pip.
10. **Why is the response 202?** The job was accepted. Its outcome is still unknown.

### Queues and accounting

11. **What is Redis responsible for?** Broker messages, rate counters, revocations and the dispatcher heartbeat. PostgreSQL owns money-like state.
12. **What is Celery responsible for?** Task transport integration and scheduling execution in separate worker slots.
13. **Why a dispatcher as well?** Committing a database transaction and sending a message are two independent operations.
14. **What if the dispatcher dies after claiming a row?** Its due time becomes eligible again after four minutes.
15. **What if publishing throws an error?** The dispatcher logs the job ID and schedules a shorter retry.
16. **What makes a duplicate POST safe?** The account lock and unique user/key pair let the handler return the original ID.
17. **What if the same key has different text?** The API rejects conflicting payloads with 409.
18. **What if two submissions compete for the last credit?** One waits on the other transaction's account lock and rechecks the remaining balance.
19. **Why keep a separate held counter?** It prevents spending committed work twice while delaying final deduction.
20. **Can a worker charge twice?** Settlement requires the current processing attempt and writes one terminal event in the same transaction.
21. **How does automatic retry work?** Attempts one and two can return to pending after delays of two and four seconds.
22. **Why a deterministic manual retry key?** Replaying a retry for one failed parent should yield the same child job.
23. **What happens when a worker disappears?** The dispatcher handles expired processing leases after 120 seconds.
24. **What happens to a forgotten pending job?** The dispatcher releases it once it exceeds the 30-minute pending age rule.
25. **Why avoid holding a transaction during sleep?** Long locks and occupied connections would limit unrelated traffic.
26. **Is delivery exactly once?** No. Retransmission is intentional. Settlement is guarded even when execution overlaps.
27. **What changes for real inference?** Add durable output storage, external idempotency, cancellation and quota-aware scheduling.

### Security

28. **Authentication versus authorization?** Login establishes identity. Every job read and retry checks permission for the requested object.
29. **Why Argon2id?** It makes password guessing computationally and memory intensive. Only a salted hash is stored.
30. **Why an HttpOnly cookie?** The frontend does not need to read or persist JWT contents in script storage.
31. **How is logout enforced?** Redis remembers the revoked token ID and the browser clears the session cookie.
32. **Is JWT data confidential?** A signature provides integrity. Do not put confidential product or payment information in claims.
33. **Why return 404 for another user's job?** It conceals whether a particular object exists.
34. **What is the second role?** A reserved monitor identity can access a minimal role-check endpoint. An ordinary member receives 403.
35. **How does RLS help?** PostgreSQL filters rows by the identity set within the current transaction.
36. **Why set identity locally?** Returning a connection to a pool must not keep the previous request's tenant setting.
37. **Can RLS contain a compromised API completely?** No. The API controls its database session and can set that context.
38. **Where is the file server?** There is none. The receipt comes from private database fields. A second guarded endpoint serves the same sample film from the application image.
39. **What does CSP protect?** It restricts permitted resource origins and prevents the page being embedded by other sites.
40. **What does the WAF do?** CRS recognizes suspicious request patterns before the application. It cannot decide ownership of a specific job.
41. **Why add a per-user limit?** The proxy network address may be shared and one signed-in account can otherwise automate many reads.
42. **Can extraction be prevented completely?** Authorized browser output can be copied. Limit volume, minimize returned data and keep proprietary rules server-side.
43. **Why inspect generated bundles?** Build-time variables can become public even when source configuration looks private.
44. **What is dangerous about test reports?** A tool can export setup state containing live session identifiers. Export only necessary measurements.

### Operations and judgment

45. **What does Compose provide?** Service discovery, repeatable networks, health dependencies, mounts and persistent volumes.
46. **Why is localhost wrong inside the frontend build?** In a customer's browser it points back to that device. Relative paths follow the deployment origin.
47. **What does Prometheus store?** Timestamped samples scraped from the API, worker exporter and browser probe.
48. **What is p95?** The value at or below which roughly 95% of observed durations fall.
49. **What does Grafana add?** A provisioned view connecting request latency, queue pressure, worker health, security counters and browser success.
50. **Why Alertmanager?** It groups firing alerts. This installation has a local receiver and no external notifications.
51. **Why can a healthy API miss an outage?** A broken browser destination can prevent any production request reaching it.
52. **How was detection measured?** The probe browser aborted generation and a script polled Alertmanager until JourneyBroken appeared.
53. **What was the bottleneck?** Four sleeping service slots left up to 47 cohort jobs pending. Twelve slots drained the burst faster.
54. **Did API latency improve by 62%?** No. That percentage applies to mean completion. Mean acceptance changed from 331.27 to 306.07 ms.
55. **Why avoid generalizing the benchmark?** It used a single local pair of bursts with synthetic waits and background activity.
56. **What do the scanners cover?** Gitleaks checks secret patterns, npm audit and pip-audit inspect dependencies, and Trivy inspects image packages.
57. **Why did the original image fail while pip-audit passed?** An image includes OS and bundled components beyond the pinned application dependency list.
58. **How would you roll back?** Restore a reviewed compatible image, refresh proxies and verify one complete journey and its ledger. Incompatible schemas need a forward fix or reviewed restore.
59. **How would you refund historical failures?** Match the original debit, insert a unique compensating record and credit only newly inserted entries in one transaction.
60. **What would you improve first?** Recheck advisories on every rebuild, protect deployment with required checks, rehearse restore and add real paging before public use.

Practice explaining each answer without reading this guide. Be explicit about what Codex generated, which evidence you personally reproduced and which work remains open.
