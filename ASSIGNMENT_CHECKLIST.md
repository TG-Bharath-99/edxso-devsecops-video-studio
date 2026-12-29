# Assignment coverage · 29 December 2026

Source reviewed in full, five pages of the local EDXSO Assignment 1. This matrix distinguishes the PDF requirements from extra production goals. V = implemented and verified locally. U = implemented but not verified end to end. P = partially implemented. B = blocked or not implemented. Candidate observations are recorded in AI_USAGE.md. All other verification is attributed to Codex.

|Task and requirement|Status|Implementation and evidence|
|---|---|---|
|1 · immediate authenticated POST, ID, GET and history|V|backend/studio.py, frontend/src.jsx, evidence/security/browser.json, evidence/load-tests|
|1 · Redis, separate Celery worker, 30–90 second simulation|V|backend/worker.py, docker-compose.yml. Default 30 measured, other delays range-checked only|
|1 · safe retry, failure and terminal release|V|backend/test_studio.py, evidence/security/release-core.txt and ledger-validation.txt|
|1 · concurrent requests, insufficient credits, idempotency and no double settlement|V|account lock, unique keys and event pairs, concurrency and replay tests. Both ledger reports have zero mismatches|
|1 · failed publish, expired attempts and abandoned reservations|V|dispatcher and controlled failure injection in test_studio.py, docs/runbooks/credits.md|
|1 · forced thread cancellation and full broker disaster recovery|P|Lease reconciliation and redispatch implemented. No forced thread cancellation or full Redis disaster exercise|
|2 · defined infrastructure, isolated network, persistent storage and environment references|V|docker-compose.yml, .env.example, scripts/setup.py, evidence/monitoring/validation-services.txt|
|2 · migrations, initialization, reproducible startup|V|backend/migrations, revision 002 on isolated fresh database. Main historic stack still 001|
|2 · deployment and rollback instructions|V|README.md, docs/runbooks/deployment.md and rollback.md|
|2 · recovery from backup and production hardening|P|Documented, no completed restore. Several services rely on process status or Prometheus instead of Docker health checks|
|3 · API rate, errors, latency, jobs, duration, health, denials and throttling|V|backend/studio.py and exporter.py, infrastructure/dashboard/studio.json, evidence/monitoring/dashboard.png. Job rates approximate|
|3 · three or more actionable alerts|V|infrastructure/prometheus/alerts.yml, rule-tests.yml and evidence/monitoring/rules.txt. All six fixtures passed|
|3 · production UI failure within five minutes|V|infrastructure/probe/probe.cjs, scripts/incident.ps1, evidence/monitoring/timing.txt. Browser request aborted, observed in 100 s|
|3 · request and job IDs|V|backend/common.py, studio.py and worker.py. Application JSON events, infrastructure output separate|
|3 · live dashboard and firing alert screenshot|V|evidence/monitoring/dashboard.png and firing.png. Worker pause alert observed at 48 s|
|4 · 50 concurrent authenticated users, bounded local run, tuning and comparison|V|tests/load/studio.js, scripts/load.ps1, scripts/tune.ps1, evidence/load-tests, docs/reports/load.md. Original pair before hardening, separate release run|
|4 · safe export format runtime rerun|V|release.json contains only metrics. Earlier summaries sanitized. See docs/reports/load.md|
|5 · exact incident, impact, detection, root cause, timeline, five or more owned actions, refund and controls|V|docs/reports/postmortem.md and PDF, 3 pages verified. Reimbursement is a proposal|
|6 · routes, roles, domains, stores, third parties and trust boundaries|V|docs/security/assessment.md and docs/architecture/attack-surface.mmd, trust-boundaries.png|
|6 · bundle and network review|V|scripts/browser.cjs, evidence/security/browser.json. Finite marker check and observed browser path, not exhaustive analysis|
|6 · login, logout, authorization, other users, privilege and private artifacts|V|backend/test_studio.py, evidence/security/release-core.txt, docs/security/assessment.md, evidence/security/browser.json|
|6 · SQL permissions and RLS, database isolation|V|backend/test_access.py, migrations/versions under backend, evidence/security/release-db.txt. Custom session identity remains a trust boundary|
|6 · WAF, throttling and controlled scraping|V|frontend/default.conf, scripts/security.cjs and evidence/security/{edge-before,edge-after,validation-edge}.txt|
|6 · bot challenge|V|CRS and declared-bot rejection. Redis-backed 90-second arithmetic prompt after repeated failures. test_login_challenge verifies prompt, consumption and success using a synthetic threshold fixture. Basic automation friction only|
|6 · findings register, visual assessment and two fixes|V|docs/security/findings.md, docs/architecture/visual-risk-assessment.png and original vs updated scanner reports|
|7 · dependency checks, secret scanner, container scanning|V|.github/workflows/verify.yml, scripts/scan.ps1 and scan_secrets.py. See evidence/scans. Executed scans do not imply a clean release|
|7 · security alerts and response runbook|V|DeniedBurst and TrafficBurst rule tests, evidence/monitoring/denied.txt, docs/runbooks/incident-response.md|
|7 · CI build, regression checks and release-gate workflow|U|Local checks executed. Remote GitHub Actions and branch protection remain unverified|
|7 · application image severity gate|V|All three runtime images passed. 54 historical API findings remediated. See evidence/scans/release-status.txt|
|Submission · editable architecture, boundaries and visual risk map|V|Eight Mermaid sources and eight PNGs in docs/architecture|
|Submission · test reports, limitations and runbooks|V|docs/reports, docs/security, docs/runbooks|
|Submission · disclosure and interview prep|V|AI_USAGE.md, LEARNING_GUIDE.md with 60 questions|
|Submission · candidate verification|V|AI_USAGE.md records the four interfaces, playback, reservation and failed-job credit behaviour confirmed by the candidate|
|Submission · public GitHub and form|B|Awaiting authorized publication, public-link check and submission|


## Submission audit

All five pages of the local assignment were checked against the seven tasks and the seven submission deliverables. The optional production exercises marked P are outside the PDF minimum. The workflow is included. Remote CI execution remains unverified.

- Part A includes the system diagram, live Grafana screenshot, firing alert, scripts, raw load evidence and comparison report.
- Part B includes trust boundaries, a visual security assessment, before and after evidence for multiple fixes, a findings register, a three-page postmortem and an incident runbook.
- Part C includes setup, rollback, limitations and the disclosure. The public repository and submission form require candidate action.
- The archive is prepared from the Git index. The assignment PDF, live settings and private tools are excluded. Only the placeholder .env.example is distributed.

See [the evidence index](docs/reports/verification.md) and [AI disclosure](AI_USAGE.md).
