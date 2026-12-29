begin transaction isolation level repeatable read read only;
select version_num from alembic_version;
select status,attempt,count(*) from jobs group by 1,2 order by 1,2;
select count(*) as hold_mismatches from (
  select u.id from users u left join jobs j on j.uid=u.id and j.status in ('pending','processing')
  group by u.id having u.held<>count(j.id)
) mismatch;
select count(*) as settlement_mismatches from (
  select j.id from jobs j left join ledger l on l.job=j.id
  group by j.id having count(*) filter(where event='reserved')<>1
  or count(*) filter(where event='charged')<>(j.status='completed')::int
  or count(*) filter(where event='released')<>(j.status='failed')::int
) mismatch;
select count(*) as balance_mismatches from (
  select u.id from users u left join ledger l on l.uid=u.id and l.event='charged'
  where u.name<>'probe_monitor' group by u.id having u.balance<>10-count(l.job)
) mismatch;
commit;
