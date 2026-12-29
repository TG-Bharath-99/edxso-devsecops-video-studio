# Operating the studio

On a fresh checkout Grafana at http://127.0.0.1:3008/d/framewell/studio uses the provisioned Prometheus datasource. Use the local admin account with the generated GRAFANA value. Prometheus at http://127.0.0.1:9098/alerts evaluates every ten seconds. Alertmanager at http://127.0.0.1:9093/#/alerts groups locally. No external paging is configured. These loopback interfaces require a trusted workstation.

## Read the dashboard

Use a 15-minute window. Top row shows API response rate, HTTP 4xx and 5xx rate, and p95 request duration. The second row shows database pending jobs and approximate two-minute change in completed and failed counts per minute. Cleanup of synthetic rows can depress these estimates. Pending rows include scheduled retries, unlike Redis list length. The third row shows Celery ping, average completed service duration and the browser outcome. The bottom row shows 401, 403 and 429 rates per minute seen by FastAPI. WAF blocks never reaching FastAPI are outside these counters. Anonymous initial session checks also count as 401s. No per-user labels are exported.

## Alerts and local rehearsal

|Rule|Signal and persistence|First action|
|---|---|---|
|JourneyBroken|Probe fails or scrape is down for 60 s|Inspect browser origin and build, check worker delay, revert faulty frontend|
|WorkerDown|No Celery ping or exporter scrape for 20 s|Check worker logs, Redis and dispatcher health|
|QueueBacklog|More than 25 pending for 20 s|Check oldest job, drain rate and capacity|
|ApiFailure|5xx fraction above 5% over 2 minutes or target down for 20 s|Check database, dependencies and request IDs|
|DeniedBurst|More than 8 denied responses in 2 minutes for 20 s|Review recent synthetic traffic and unauthorized sessions|
|TrafficBurst|More than 4 responses/s over a minute for 20 s|Check legitimate load and abusive activity|

Run `docker compose exec -T -w /etc/prometheus prometheus promtool test rules rule-tests.yml` to test all six expressions without generating traffic. See evidence/monitoring/rules.txt. These are synthetic series. Live observations include JourneyBroken, QueueBacklog, DeniedBurst and WorkerDown. API failures and abnormal volume were tested with rule fixtures only.

The isolated browser signs in, enters a product and waits for the same-origin generation response and completed row. It starts another cycle 30 seconds after finishing. A fresh page uses an internal HTTP testing origin. The probe is configured to permit browser UUID generation there. It does not alter desktop browser settings. Maintenance replenishes only probe_monitor and removes its terminal data after ten minutes. Unfinished jobs use normal reconciliation.

To rehearse, wait for studio_journey=1 with no existing journey alarm and no backlog. From PowerShell run `./scripts/incident.ps1` with the optional screenshot tooling in README. Only the probe's own generation request is aborted. A finally block removes the fault marker. Verify a subsequent healthy journey. If interrupted, inspect the probe marker and remove only the temporary /tmp/broken flag in the project probe. Rehearsal replaces the timing and firing evidence. Use a separate copy if preserving the original. For the validation stack set $env:STUDIO_CHECK to 1 first.

Measured time from marker creation to Alertmanager observation was **100 seconds**. firing-browser.png records the original groups. The newer firing.png shows the validation queue alert during the release burst. The local burst overlapped the original exercise, so repeat in isolation before setting a service objective. The earlier zero-second stop test was invalid because of a pre-existing scrape error, documented in probe-down.txt. A separate pause of the validation worker produced WorkerDown after **48 seconds**. It resumed and answered ping. DeniedBurst was observed during a group of 401s with no valid onset measurement. The failed journey simulation blocks a request at the browser. It leaves the released assets intact. The five-minute objective is demonstrated in the measured case only. A hung browser, extended backlog or slow timeout chain can delay diagnosis.

## Capture and trace

Open the dashboard, set last 15 minutes, refresh and capture the panel values without credentials. For a live alert, open Alertmanager during the drill, expand the matching group and capture labels and time. Existing screenshots are in evidence/monitoring. For a specific job, locate X-Request-ID in the browser, then filter `docker compose logs api worker dispatch` by that UUID and the associated job UUID. Keep logs private. Structured application events exclude product text, credentials and tokens. Infrastructure startup output is separate.
