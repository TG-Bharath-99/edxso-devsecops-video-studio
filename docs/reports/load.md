# Fifty-user generation burst

## Result

All 50 authenticated generation requests in each run returned an ID. All 100 jobs reached completed. Increasing Celery threads from four to twelve reduced measured mean time to completion by 129.55 seconds, about 62%. This is one pair of local observations. It does not predict performance for real video inference.

|Metric|Before · 4 threads|After · 12 threads|
|---|---:|---:|
|Accepted / requested|50 / 50|50 / 50|
|Generation failures|0%|0%|
|Total HTTP requests including setup|150|150|
|Overall HTTP requests/s|35.79|38.88|
|Iterations/s including setup time|11.93|12.96|
|Average acceptance ms|331.27|306.07|
|p95 acceptance ms|409.03|395.66|
|p99 acceptance ms|411.92|407.97|
|Job creation span s|0.2401|0.3652|
|First sampled pending / active|47 / 3|38 / 12|
|Maximum observed active in cohort|4|12|
|Mean completion s|208.40|78.85|
|Maximum completion s|390.93|150.23|
|Worker memory sample MiB|116.3|66.25|

k6 rates include registration and login. Dividing 50 iterations by the reported rate gives approximately 4.19 and 3.86 seconds including setup. The short creation span measures database timestamps across the burst. Neither statistic is a sustained capacity estimate. The custom accept_ms trend includes only POST generate. CSV completion times measure database creation to finalization, including queue wait. SQL polling roughly every five seconds can miss short peaks.

## Diagnosis and limits

The first sample held 47 of 50 jobs pending. With four slots occupied, completions came in waves about 30 seconds apart. A separate test job occupied one slot early in the baseline. Simulated service time was intentionally fixed at 30 seconds. The ideal ceilings are 8 and 24 jobs/minute, before polling, retries and competition. Average throughput across each drain window was approximately 7.7 and 19.9 completions/minute using 50 divided by maximum completion time. The queue grew long before API errors appeared. There was no observed API breaking point.

The follow-up changed worker concurrency only for this workload. The increase is appropriate for sleeping threads. Real compute, GPU memory or a paid upstream quota could require smaller limits. CPU snapshots are instantaneous and include startup effects. Background monitoring, an overlapping browser fault drill, image scans and builds add noise. The two runs used distinct synthetic users. The test preceded the later schema hardening and transaction-scope adjustment. Rerun on the final revision before drawing release conclusions.

## Reproduction

Windows with WSL2, Docker Desktop, Linux engine 29.9.3, 14 CPUs, 7.508 GiB, Compose 5.7.1. One API process, one threaded Celery worker with prefetch one, one dispatcher, PostgreSQL 16, Redis 7.4, React via Nginx and CRS. No per-container CPU quotas. k6 1.2.3 runs on edxso_studio_edge. The address is fixed to the local gateway. Setup creates 50 temporary names with ten demo credits and signs them in. Each VU submits one product using its own session and key, maximum 40 seconds for the burst. No external targets.

Use an idle test installation. In PowerShell, set `$env:SLOTS='4'`, run `docker compose up -d --no-deps worker` and wait for health. Run `./scripts/load.ps1 before`. After 50 completions run `./scripts/tune.ps1`. The script sets 12 slots for the worker. Keep 12 in local configuration to persist the change. Do not replace workers during active jobs. Each named run overwrites its corresponding evidence files. Archive prior results first. The test leaves synthetic records in this project's database.

Evidence in evidence/load-tests includes k6 console reports, metric JSON, SQL time series and Docker snapshots. The original k6 JSON contained setup session data. Only metrics and check groups were retained. Future handleSummary output explicitly selects metrics and uses the newer k6 summary shape. The revised script passed k6 inspect and was exercised again on the validation deployment. See the separate release run below.

## Release confirmation ? 29 December 2026

The hardened revision 002 validation stack ran a separate 50-user burst with 12 slots, the same 30-second delay and the safe metrics-only exporter. Run `./scripts/load.ps1 release -Validation` only in this lab. A fresh installation with default names uses `./scripts/load.ps1 release`. Archive prior evidence first.

- 50 accepted, 50 completed, 0 failed requests across all 150 HTTP calls. Overall HTTP rate 33.21/s and 11.07 iterations/s including setup.
- Mean acceptance 470.26 ms, p95 559.74 ms and p99 564.83 ms. Acceptance was slower than in both original runs. A single validation burst cannot establish the cause.
- First sample contained 39 pending and 11 processing. The synthetic browser shared capacity. Mean completion was 80.68 s and maximum completion 150.88 s. At the final sample, no cohort work remained and all ledger checks matched.
- This was a release smoke check, not a controlled third comparison. The stack had recently restarted. A caption update and frontend restart occurred during queue drain after the acceptance burst. The browser probe recovered. The raw files are release.json, release.txt and release.csv. The JSON contains only metrics. For k6 Rate accept_errors, use the rate field, which measures the fraction of true error observations. The checks metric independently confirms 50 passes.
