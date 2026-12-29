from alembic import op

revision = "002"
down_revision = "001"


def upgrade():
    op.execute("""
    create function public.monitor_cleanup(secret_hash text) returns void
    language plpgsql security definer set search_path=pg_catalog,public as $$
    declare account uuid;
    begin
        if secret_hash is not null then
            insert into public.users(name,hash) values('probe_monitor',secret_hash)
                on conflict(name) do update set hash=excluded.hash;
        end if;
        update public.users set balance=10 where name='probe_monitor' returning id into account;
        delete from public.ledger where uid=account and job in
            (select id from public.jobs where uid=account and finished<now()-interval '10 minutes');
        delete from public.jobs where uid=account and finished<now()-interval '10 minutes';
    end $$;
    revoke execute on function public.monitor_cleanup(text) from public;
    grant execute on function public.monitor_cleanup(text) to runner;
    revoke select on public.users from runner;
    grant select(id,balance,held) on public.users to runner;
    create function public.authenticate(login_name text) returns table(id uuid,hash text)
      language sql security definer set search_path=pg_catalog,public as $$
      select id,hash from public.users where name=login_name
    $$;
    revoke execute on function public.authenticate(text) from public;
    grant execute on function public.authenticate(text) to web;
    alter table users enable row level security;
    create policy register on users for insert to web with check(left(name,6)<>'probe_');
    create policy account on users for select to web
        using(id=nullif(current_setting('app.uid',true),'')::uuid);
    create policy holds on users for update to web
        using(id=nullif(current_setting('app.uid',true),'')::uuid);
    create policy settle on users to runner using(true);
    revoke insert on users from web;
    grant insert(name,hash) on users to web;
    revoke select on users from web;
    grant select(id,name,balance,held) on users to web;
    """)
