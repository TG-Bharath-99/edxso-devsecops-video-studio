# Submission verification · 29 December 2026

## Scope

OpenAI Codex operated this synthetic local lab. No production targets were involved. The PDF was read in full. All timestamps in the fictional incident are IST. Database and alert logs generally use UTC. The local candidate is edxso_validation on 8188 with schema 002. The earlier edxso_studio on 8088 was preserved for the original measurements and credential maintenance. It does not represent the release image.

## Evidence index

|What to check|Actual evidence|Interpretation|
|---|---|---|
|Request and worker lifecycle|[Core results](../../evidence/security/release-core.txt), [studio](../../evidence/security/studio.png)|Eight cases passed including identity, concurrency, settlement, expired holds, failed publication and the one-time login challenge|
|Database isolation|[SQL role test](../../evidence/security/release-db.txt), [ledger](../../evidence/security/ledger-validation.txt)|Role has no superuser or RLS bypass, direct balance editing or job deletion. Compare ledger counts with account state.|
|Browser journey|[Network summary](../../evidence/security/browser.json) and [WebM sample](../../evidence/sample.webm)|Recorded paths, response codes, finite marker scan, decoded dimensions and advancing currentTime. The public sample is intentionally fictional. Access to a person's job data remains guarded.|
|Edge protection|[Gateway retest](../../evidence/security/release-edge.txt) and [findings](../security/findings.md)|Unauthorized responses, CRS and declared bot blocks, read throttling and dependency comparisons|
|Deployment|[Container states](../../evidence/monitoring/validation-services.txt) and [deployment runbook](../runbooks/deployment.md)|Compose-managed services, private stores, schema 002 and successful migration|
|User journey detection|[100 s drill](../../evidence/monitoring/timing.txt), [original firing groups](../../evidence/monitoring/firing-browser.png)|A browser-local generation request failed before reaching the server. The early zero-second observation was discarded.|
|Monitoring|[Grafana](../../evidence/monitoring/dashboard.png), [Alertmanager](../../evidence/monitoring/firing.png), [worker drill](../../evidence/monitoring/worker.txt), [rule fixtures](../../evidence/monitoring/rules.txt)|Twelve panels, live queue alert during the release run, 48 s worker detection and six rule fixtures. Local receiver only.|
|Load|[Method and results](load.md)|Original paired comparison and separate release measurements, including slower observed request acceptance|
|Incident|[Postmortem PDF](postmortem.pdf)|Three pages of timeline, impact, detection analysis, proposed refunds and preventive actions|
|Security gates|[Scan reports](../../evidence/scans/), [release policy](../security/release-policy.md)|All three high and critical image gates passed locally. See the prior reports under initial/ and api-debian.txt for comparison. GitHub execution is pending.|

## Reproduction and exceptions

The first new browser run encountered a queued job and exceeded the test's wait. The job eventually completed. Subsequent browser checks recorded successful playback. A separate publish failure test originally raced the continuously running dispatcher. The [failure](../../evidence/security/publish-race.txt) is preserved. The replacement uses a leased synthetic job, injects a broker exception into the actual publication function, then verifies the retry time and retained reservation. Normal dispatch separately requires both the scheduled ready time and the next due time. The original abandonment failure and the commit-scope correction are discussed in the findings register.

The six previously exposed main project values were already rotated and older main Grafana sessions revoked during the preceding maintenance session. Reverification used the independent credentials for each environment and did not export values. The validation dashboard accepts the administrator from its own generated file. The original credentials cannot be assumed safe if copied elsewhere. Review any third-party copies independently.

Scanner output represents a point in time. A zero high/critical result is not a statement that software has no vulnerabilities. Static assets and synthetic screenshots may be copied by a viewer. The system does not claim to prevent legitimate browser users from retaining received content.

## Candidate-confirmed verification

The candidate personally confirmed the following checks on 29 December 2026.

- AI Video Studio, Grafana, Prometheus and Alertmanager each opened successfully.
- A simulated generation completed and its video played successfully.
- Credits were reserved during generation.
- The candidate triggered an intentional failure using `[fail]` and confirmed that it caused no permanent credit deduction.

The automated tests, security scans, load measurements, alert timing and database audits are attributed to Codex. No independent candidate verification of those results is claimed.

## Publication status

The seven technical tasks and required local evidence are mapped in [the checklist](../../ASSIGNMENT_CHECKLIST.md). The final packaging review reused the recorded test evidence without rebuilding the services or rerunning the workload. GitHub Actions execution, signed-out access to the public repository and submission through the employer’s form remain external steps.
