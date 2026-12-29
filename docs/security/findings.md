# Findings and retests

Severity is local triage priority. Scanner severity is preserved separately. Evidence references are relative to evidence/. No exception has been granted.

|ID · severity|Asset and evidence|Business effect|Fix and owner|Status and retest|
|---|---|---|---|---|
|F01 Critical|Frontend build tools. scans/npm-before.txt|Vite and esbuild advisories expose developer workflows, particularly on Windows|Frontend owner updated pinned dependencies and lockfile|Closed for audited tree. scans/npm-after.txt reports zero. Static production build does not run the dev server.|
|F02 High|History. security/edge-before.txt shows 220 successful reads|Automated copying can drain permitted content and consume resources|API owner added Redis per-account read limit|Closed for bounded burst. security/edge-after.txt and validation-edge.txt show 45 successes then 429. Slow extraction remains possible.|
|F03 High|Python dependencies. scans/pip-before.txt|Vulnerable framework, token and installer versions increase exposure|API owner updated dependencies and pinned resolved tree|Retested. scans/pip-after.txt reports no known vulnerabilities. Image issues remain separate.|
|F04 Critical|Probe build. scans/initial/probe.txt reports 1 critical and 39 high across targets|Unnecessary runtime build tooling expands exposure. The critical cross-spawn finding concerns Windows and the probe is Linux.|Platform owner separated Node build and Alpine Chromium runtime|Retested. scans/probe.txt reports zero high or critical in scanned targets.|
|F05 High|Nginx image. scans/initial/frontend.txt has 9 high|Outdated runtime packages increase exposure|Platform owner upgraded Alpine packages|Retested. scans/frontend.txt has zero high or critical.|
|F06 High|API image. scans/api-debian.txt reports 53 OS highs and one Python high|Potential exposure in runtime or bundled tooling, including setuptools CVE-2025-47273|Platform owner switched the runtime to pinned Python 3.12 Alpine and uninstalled pip after pip check, removing its bundled setuptools component|Closed for the candidate. scans/api.txt and release-status.txt show zero high or critical findings. The old compatibility stack is outside this result.|
|F07 High|k6 setup sessions in local JSON. Initial redacted scan detected 100 JWT matches|Publishing active session identifiers could allow demo impersonation|QA owner removed setup_data before publication and restricted future exports to metrics|Prospective tree retested clean in scans/gitleaks.txt. Prior unsafe JSON intentionally not retained. Revised output is restricted to metric fields.|
|F08 Medium|API transaction boundary. security/final-core.txt shows pending in abandoned-job test|A response could precede commit and confuse immediate reads|Backend owner set function-scoped transaction dependency|Retest security/hardened-core.txt passed. Race was plausible, not proven as sole cause.|

## Two reproducible comparisons

|Control|Before|After|
|---|---|---|
|History burst|220 × 200|45 × 200 then 429|
|npm audit|1 critical and 1 low|0 reported|
|Probe image|1 critical and 39 high|0 high or critical|

The release image inventory was cross-checked against running container IDs. A generic key pattern initially matched the public Docker digest after the label api. The inventory now places each full digest under a Docker image ID heading. No credential was present in that field and no scanner rule was exempted. See release-images.txt and gitleaks.txt under evidence/scans.

These are text and scanner outputs from the owned local application. No deliberately vulnerable deployment is required to reproduce the final checks.
