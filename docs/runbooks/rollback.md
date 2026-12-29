# Rollback

1. Freeze deployments, record release identifiers and preserve request and job IDs. Stop new generation through the project's gateway during unsafe billing behaviour. Check pending and processing counts and allow healthy workers to finish.
2. Decide whether data changed. For a frontend-only regression, tag the last reviewed local image ID as edxso_studio-frontend and use `docker compose up -d --no-build --no-deps --force-recreate frontend`. After its health check succeeds run `docker compose restart gateway`. Refresh the entry page in both a cached and fresh browser.
3. For API changes, verify compatibility with the current schema. Reapply the known good API tag and recreate api, worker, dispatch, exporter and provision together with --no-build --no-deps. Restart the two proxies in order. Keep credentials paired with the original volume.
4. No destructive downgrade is supplied. Revision 001 code cannot safely run against 002. Use a forward fix or restore a verified backup to a separate instance with role grants, then reconcile post-backup transactions before switching. Obtain explicit approval for a data restoration.
5. Confirm a real journey, one debit, private artifact access, alert recovery and queue drain. Record recovery time and notify affected users. This procedure has not been rehearsed as a full restore.
