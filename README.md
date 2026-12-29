# Framewell · simulated AI video studio

A fictional EDXSO internship demonstration of asynchronous generation, safe credit settlement and private product data. The interface accepts fictional product details and returns a simulated result. There is no real AI integration or customer data.

![System architecture](docs/architecture/system-architecture.png)

[Watch the simulated sample](evidence/sample.webm) · [Studio screenshot](evidence/security/studio.png) · [Local verification report](docs/reports/verification.md)

## Try it locally

Use Windows with Docker Desktop in Linux container mode, Compose v2.24.4 or later, Git and the Windows Python launcher. Python 3.12 slim builds the preview. The deployed API and workers use Python 3.12 Alpine 3.23. Local Python is used via py for utilities. Node 22 is needed only for optional host-side browser and JS checks. The measured environment offered 14 CPUs and 7.508 GiB. Allow space for browser images and scanner databases. No cloud account or payment is required.

The commands below work in PowerShell and CMD from a **fresh checkout**. Confirm 8088, 3008, 9098 and 9093 are unused and the project name edxso_studio is free. Skip setup when .env exists. It intentionally refuses to overwrite it.

```text
docker context show
docker compose ls
netstat -ano
py scripts/setup.py
docker compose config -q
docker compose build api frontend probe
docker compose up -d
docker compose ps -a
```

Expect the migrate job to exit 0. Allow a minute for checks. For an unchanged installation use `docker compose stop` and `docker compose start`. Do not remove volumes. See [deployment](docs/runbooks/deployment.md) and [rollback](docs/runbooks/rollback.md) before updating an existing installation.

|Interface|Address|
|---|---|
|Studio|http://127.0.0.1:8088/|
|Grafana|http://127.0.0.1:3008/d/framewell/studio|
|Prometheus|http://127.0.0.1:9098/alerts|
|Alertmanager|http://127.0.0.1:9093/#/alerts|

The original development workspace also has a distinct validation instance at **http://127.0.0.1:8188/** with hardened schema 002. Its Grafana, Prometheus and Alertmanager ports are 3108, 9198 and 9193. The original instance on 8088 preserves the earlier measurement environment. See [progress](PROGRESS.md) for exact revision differences. Fresh installations use the latest source. Log in to Grafana as admin. Use GRAFANA from .tools/validation.env for 3108 and from .env for 3008. These settings are generated locally and are excluded from Git. Cookies on the same hostname can collide across ports, so use separate browser profiles for simultaneous logins.

### Demonstrate the workflow

Choose **Create an account**. Pick a fictional name of 3–40 letters, digits or underscores and a unique 12–128 character passphrase. Never reuse an existing password. Try a Luna lamp and a warm evening product shot. Watch available and reserved credits, then select **Play preview** or open the simulated text receipt. A silent six-second sample shows a fictional Luna lamp. It is shared across products and explicitly labelled as simulated. An exact brief of `[fail]` exercises three failed attempts and a release. Retrying this deterministic example fails again. The dedicated monitor is provisioned automatically. Grafana uses admin with the generated GRAFANA setting. Do not share local settings.

## How it works

React, Vite and Tailwind build static assets. Nginx forwards same-origin requests through the CRS-protected entry point. The client has no configurable absolute production API URL. FastAPI validates input and checks an HttpOnly JWT. Argon2id hashes passwords. SQLAlchemy Core provides bound SQL and transactions, with explicit locking and PostgreSQL policies in Alembic. We use Core for the ledger and claims instead of ORM entity mappings. A due job row doubles as a durable outbox. Redis carries Celery messages, rate counters and revocations. A separate dispatcher retries failed publication. The worker sleeps for the configured delay and settles a fenced attempt. [Credit lifecycle](docs/runbooks/credits.md).

The API, worker, dispatcher, exporter and maintenance process share one Python image. The frontend contains the static reverse proxy. Monitoring uses Prometheus for queries and rules, Grafana for provisioned panels, Alertmanager for local alert groups and a Chromium browser for journey monitoring. Worker code and API integration tests live under backend to share its image. k6 provides bounded local load. GitHub Actions coordinates the checks described in [release policy](docs/security/release-policy.md).

## Configuration

.env.example contains replacement markers and non-secret defaults. ROOTPASS initializes PostgreSQL. APIPASS and WORKPASS belong to separate roles. SIGNING protects sessions. PROBE and GRAFANA apply to local service accounts. SECONDS_PER_JOB must be 30–90. SLOTS defaults to 12 after measurement. HTTPS=1 requires a real TLS deployment with compatible browser probing. Do not expose this local HTTP deployment. Keep generated files outside version control.

## HTTP interface

All browser requests use /api. POST requests require application/json and the X-Studio header set to 1. The browser manages the session cookie. No token belongs in a URL. Use a unique UUID Idempotency-Key for each new generation and reuse it for retries of that submission.

|Method and route|Input or result|
|---|---|
|POST /api/register|name, password. Creates ten demo credits|
|POST /api/login|name, password. Sets a one-hour session|
|GET /api/jobs|Profile, available and reserved balances, job and ledger history|
|POST /api/generate|product up to 80 characters, brief up to 500. HTTP 202 with id|
|GET /api/jobs/{id}|Owner status, attempt, details and timestamps|
|POST /api/jobs/{id}/retry|Empty object. One child per failed parent|
|GET /api/jobs/{id}/artifact|Owner-only completed text output|
|GET /api/jobs/{id}/preview|Private WebM stream. Requires completion and supports byte ranges|
|GET /api/monitor|Reserved role check|
|POST /api/logout|Empty object. Revokes and clears the session|

Check 401 for expired sessions, 402 for insufficient available credits, 403 for disallowed actions, 404 for unavailable jobs, 409 for state or key conflicts, 422 for invalid input and 429 for throttling. Poll status every few seconds.

## Verification

Run against this local disposable demo only. These commands create fictional records. From CMD, invoke a PowerShell script with `powershell -NoProfile -File scripts/test.ps1`. No change to system policy is required.

```powershell
./scripts/test.ps1
node --test frontend/client.test.js
node scripts/security.cjs
Get-Content scripts/reconcile.sql | docker compose exec -T db psql -U postgres
docker compose exec -T -w /etc/prometheus prometheus promtool test rules rule-tests.yml
py scripts/scan_secrets.py
```

For optional evidence tools use `npm install --prefix .tools playwright-core@1.66.1 mermaid@13.0.0 --ignore-scripts` with an installed Edge browser. Run `node scripts/browser.cjs`, `node scripts/diagrams.cjs` or `node scripts/pdf.cjs`. These replace their respective evidence or exports. For browser dashboard capture prefer manual login as described in [monitoring](docs/runbooks/monitoring.md).

## Evidence and submission

- [Assignment checklist](ASSIGNMENT_CHECKLIST.md) · [progress](PROGRESS.md) · [AI disclosure](AI_USAGE.md) · [learning guide](LEARNING_GUIDE.md)
- [Diagrams and editable sources](docs/architecture/) · [security boundaries](docs/architecture/trust-boundaries.png) · [risk assessment](docs/architecture/visual-risk-assessment.png)
- [Dashboard](evidence/monitoring/dashboard.png) · [firing alerts](evidence/monitoring/firing.png) · [load comparison](docs/reports/load.md)
- [Postmortem](docs/reports/postmortem.md) · [three-page PDF](docs/reports/postmortem.pdf) · [incident response](docs/runbooks/incident-response.md)
- [Security tests](docs/security/assessment.md) · [findings](docs/security/findings.md) · [limitations](docs/reports/limitations.md)

The latest three local application images passed the high and critical Trivy gate. No remote CI execution or repository publication is claimed. Review the disclosure and evidence independently before any submission.

## Reviewing the submission

Start with [verification and personal sign-off](docs/reports/verification.md). The demonstration ports above are local only. Public reviewers should use the evidence files or start their own copy. The commands below are only for the original validation workspace. A fresh clone uses the default ports and setup instructions above.

```powershell
$stack = @('-p','edxso_validation','--env-file','.tools/validation.env','-f','docker-compose.yml','-f','tests/validation.yml')
docker compose @stack ps -a
docker compose @stack exec -T -w /etc/prometheus prometheus promtool test rules rule-tests.yml
Get-Content scripts/reconcile.sql | docker compose @stack exec -T db psql -U postgres
```

The candidate’s confirmed checks are recorded in [AI_USAGE.md](AI_USAGE.md). Keep the original assignment, .tools and all environment files except .env.example private. Do not publish a real customer, login credential or session cookie.
