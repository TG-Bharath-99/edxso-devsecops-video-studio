# Credit reconciliation

Accounts start with ten fictional credits. Available equals balance minus held. POST locks that account before checking a UUID idempotency key. The same key and payload return the original ID. A different payload conflicts. Insert the pending job, increment held and write reserved atomically. A job row is also its outbox. Due rows are marked for redelivery in four minutes before publication. A publish exception brings the next try forward to five seconds. Polling resumes after restart.

A conditional update claims pending work and increments attempt. No DB transaction is held during sleep. Success subtracts one held and one balance unit with a charged ledger entry. Recoverable failures retain the hold for two and four seconds of backoff. The third failure releases it. A manual retry creates a new reservation with a deterministic key tied to the failed parent. A repeat returns that child. The exact brief [fail] always fails, including manual retries.

A 120-second lease fences abandoned processing. Old attempt results cannot settle newer attempts. A pending job older than 30 minutes is released. Thread workers cannot forcibly interrupt arbitrary hung native code. The lease protects accounting and a stuck worker may require replacement. Reprocessing can repeat compute, while a row lock, state check and unique job/event pair prevent duplicate settlement.

Run this read-only check in `docker compose exec db psql -U postgres`. Investigate any returned rows before manual intervention. The synthetic monitor replenishes balance separately, so exclude it from historical cost totals.

```sql
select u.id,u.held,count(j.id) as outstanding
from users u left join jobs j on j.uid=u.id and j.status in ('pending','processing')
group by u.id having u.held<>count(j.id);

select j.id from jobs j left join ledger l on l.job=j.id
group by j.id having count(*) filter(where event='reserved')<>1
or count(*) filter(where event='charged')<>(j.status='completed')::int
or count(*) filter(where event='released')<>(j.status='failed')::int;
```

Releasing a hold is distinct from refunding an existing debit. For historical erroneous charges follow the proposed reviewed compensating-entry procedure in the postmortem. There is no refund API.
