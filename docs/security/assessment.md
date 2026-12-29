# Security assessment

Scope is the fictional Framewell localhost lab. No external systems were probed. The review combined source inspection, browser automation, two-account API checks, SQL privilege checks, a bounded authenticated history read test and a scanner user-agent fixture. Evidence paths are relative to evidence/.

![Asset threat control and evidence map](../architecture/visual-risk-assessment.png)

## What an agent can see and copy

|Entry or asset|Who can reach it|Control and evidence|
|---|---|---|
|127.0.0.1:8088 / and hashed assets|Any local visitor|Public UI includes labels, route names and client validation. No confidential logic is assumed safe here. security/browser.json|
|POST /api/register and /api/login|Guest|Schema constraints, reserved monitor prefix, Argon2id and Redis budget. No signup verification in this demo.|
|POST /api/generate and /api/jobs/{id}/retry|Signed-in member|Cookie, custom header, UUID key, ownership, serialized hold. security/release-core.txt|
|GET /api/jobs and /api/jobs/{id}|Owner|Database policies and owner filters. History returns at most 50 jobs and 100 transactions. Read budget shared across sessions for this user.|
|GET /api/jobs/{id}/artifact|Completed job owner|No public bucket. Server produces a simulated plain-text receipt from private columns. The separate /preview endpoint streams a fixed six-second WebM from the private application image after the same ownership and completion checks. No user-generated media is saved.|
|POST /api/logout|Session holder|Revokes JWT ID in Redis and clears cookie. Replay is tested.|
|GET /api/jobs/{id}/preview|Private WebM stream. Requires completion and supports byte ranges|
|GET /api/monitor|Dedicated probe identity|Reserved name assigned only by maintenance. Returns a role confirmation. Member denied in tests.|
|/metrics and /health|Internal service networks|The public proxy forwards only /api/. Keep Docker network peers trusted.|
|PostgreSQL and Redis|Private Docker network|No host bindings. Web and runner roles separated. Redis relies on network isolation.|
|3008, 9098, 9093|Local operators|Grafana login. Prometheus and Alertmanager are localhost-only and unauthenticated. Protect the host.|
|Build registries and audit services|Build or review time|Dependency names and versions may go to registries. No video vendor, payment API or external runtime account.|

The separate validation project uses ports 8188, 3108, 9198 and 9193. The browser script asserts one origin and no query strings for that flow, checks session invisibility to document.cookie and inspects the loaded script for a finite set of configuration, service and simulation markers. It saves paths and status only. The API base /api is public. Database URLs, signing material and monitor credentials are private. Browser developer tools can display the user's own request headers and output. HttpOnly prevents direct script access to the cookie, not actions performed by compromised same-origin code. An authorized agent can replay permitted reads, save the text or take screenshots. Keep algorithms, prompt templates and charging on the server. No private prompt is needed for this simulation.

## Boundaries and residual risk

Requests pass through CRS then a static Nginx proxy. CSP limits scripts and connections to self. No cross-origin allow-origin is configured by the app. State-changing requests need X-Studio and same-site cookies. Local HTTP omits Secure by default. Require TLS and HTTPS=1 before a remote deployment. JWT lifetime is one hour. Revocation depends on Redis availability and persistence.

Web cannot delete jobs, mint balances, read password hashes directly or bypass RLS. It sets the identity transaction-locally from a verified token. Policies are defense in depth for missing predicates. An attacker controlling the API database session could set another tenant context or use the authentication function. The runner is cross-tenant by design. Migration 002 restricts maintenance to a fixed-search-path function operating on the synthetic account. Review function grants and role separation for any real deployment.

CRS blocked a scanner user-agent fixture. The static layer also rejects a declared test bot. These are signatures, not robust browser challenges. The per-IP limit can group several users behind the reverse proxy. The per-user budget limits authenticated GETs to 45 per 60-second window even across sessions. A slow or distributed client can still copy permitted content. Rate windows have boundary effects. Multiple fake accounts could farm demo credits. Consider verified enrollment, adaptive challenges, tenant quotas and content watermarking before public exposure. After three invalid password attempts in five minutes, login requires a one-time arithmetic challenge bound to the account for 90 seconds. Redis consumes the answer on use. The API returns a question and identifier, and React renders an answer field. This adds friction to basic scripts. Automated solvers can still answer and attackers could trigger nuisance prompts. No browser fingerprinting or outside CAPTCHA provider is used.

## Retest procedure

Run scripts/test.ps1 after startup, then node scripts/security.cjs on an idle local instance. It creates its own fictional account, checks headers, sends two declared fixtures and reads its own history until 429 or 220 reads. Do not loop it or use a public host. Inspect the browser with synthetic data only. Filter network requests by /api, verify the destination, cookie flags and cache policy, and inspect the loaded bundle for service names and secrets. Never save an unsanitized HAR. Test a second account against the first ID and check that it cannot read, retry or download. Tests use PostgreSQL inside Compose. No live third-party targets or credential attacks are involved.
