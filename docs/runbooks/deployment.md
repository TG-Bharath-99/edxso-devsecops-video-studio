# Local deployment

Use the repository root in PowerShell or CMD. Check git status, docker context show, docker compose ls and netstat -ano first. If another project uses edxso_studio or any of 8088, 3008, 9098 or 9093, stop here and select nonconflicting bindings in a reviewed override. Never stop an unrelated service.

On a fresh checkout run `py scripts/setup.py` once. This exclusively creates .env with random hex values. Protect it and retain the values for this data volume. Replacing it does not rotate the roles inside PostgreSQL. Do not share the expanded Compose configuration.

```text
docker compose config -q
docker compose build api frontend probe
docker compose up -d
docker compose ps -a
docker compose exec -T prometheus promtool check rules /etc/prometheus/alerts.yml
curl.exe -I http://127.0.0.1:8088/
```

The Python build uses a slim preview stage for a silent fictional sample and an Alpine runtime without pip. The migration container should exit 0. One-shot Alembic runs before the API and workers. Services using the same Python image need only one build. Grafana provisioning can take another minute. Check the dashboard, register a fictional account and verify one completed artifact and a single charge. Check the probe result after startup. Use `docker compose stop` and `docker compose start` for this stack only. Use up after changing configuration.

## Change control

Before a release, require a clean release gate, review base image digests and changes to grants, and record the commit, image IDs and schema revision. Back up only this project's database to a restricted, ignored location and test restore in isolation. A local example is `docker compose exec -T db pg_dump -U postgres -Fc -f /tmp/studio.dump` followed by `docker compose cp db:/tmp/studio.dump .tools/studio.dump` after creating .tools. Protect backups as sensitive. Role definitions and credentials need separate protected recovery. Do not publish either.

Prefer additive migrations compatible with both versions. A fresh migration from revision 001 to 002 changes login permissions. Schedule maintenance, drain processing and deploy the matching API and migration together. Restart frontend after changing API addresses, then gateway after changing frontend addresses, since proxy names may have been resolved at startup. Test both fresh and existing sessions before opening traffic.
