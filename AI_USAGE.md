# AI assistance disclosure

OpenAI Codex assisted with the assignment in the local project directory. This includes substantial implementation and documentation. The candidate’s own checks are listed separately below.

## Work assisted

Codex read the supplied PDF, mapped requirements and proposed the same-origin proxy, durable pending-job outbox, fenced Celery attempts, balance holds and PostgreSQL role boundaries. It generated application code, frontend styling, migrations, Docker definitions, monitoring, release checks, tests, validation scripts, diagrams, reports, runbooks, postmortem and interview material. It used synthetic records and simulated delays. It did not contact EDXSO, publish a repository or submit anything.

## Automated verification

Codex ran Compose checks and deployments, API and SQL integration tests, a browser journey, controlled local access tests, Prometheus configuration and rule checks, a browser fault drill, a worker availability drill, three k6 bursts, npm audit, pip-audit, Trivy and Gitleaks. It rendered diagrams and a three-page PDF and captured actual dashboard, alert and app screenshots. See ASSIGNMENT_CHECKLIST.md for evidence.

The first worker task naming mismatch, scrape format error, ineffective initial burst control, vulnerable dependencies and k6 setup tokens were found during verification. Codex changed the implementation and recorded retests. A first abandonment test failed and a later seven-test run passed after adjusting transaction scope. The database privilege test also passed. Main and validation ledgers had zero measured mismatches. The original API image had 54 high findings. Codex changed the runtime and removed pip from the deployment image, then reran Trivy. All three runtime image gates passed. The GitHub Actions workflow has not run remotely.

Codex also corrected a publication-test race, added a single-use login challenge, rendered the fictional Luna lamp sample as a silent WebM and verified browser playback. The final local suite passed eight core cases, one database permissions case and one frontend test. Codex identified separate Grafana configurations, rotated the original project secrets and verified service recovery. It prepared the Git index and a submission archive. No remote repository was created and no assignment was submitted.

## Candidate-confirmed verification

The candidate personally confirmed the following checks on 29 December 2026.

- AI Video Studio, Grafana, Prometheus and Alertmanager each opened successfully.
- A simulated generation completed and its video played successfully.
- Credits were reserved during generation.
- The candidate triggered an intentional failure using `[fail]` and confirmed that it caused no permanent credit deduction.

The automated tests, security scans, load measurements, alert timing and database audits are attributed to Codex. No independent candidate verification of those results is claimed.
