import os
import re
from alembic import op

revision = "001"
down_revision = None


def upgrade():
    for role, name in [('web','APIPASS'), ('runner','WORKPASS')]:
        password = os.environ[name]
        if not re.fullmatch('[a-zA-Z0-9]{32,128}',password):
            raise ValueError("Use generated credentials")
        op.execute(f"create role {role} login password '{password}'")
    op.execute("""
    revoke create on schema public from public;
    create table users(
      id uuid primary key default gen_random_uuid(), name text unique not null,
      hash text not null, balance int not null default 10, held int not null default 0,
      check(balance>=held and held>=0));
    create table jobs(
      id uuid primary key default gen_random_uuid(), uid uuid references users not null,
      product text not null, brief text not null, idem uuid not null, unique(uid,idem),
      status text default 'pending' not null, attempt int default 0 not null,
      ready timestamptz default now(), due timestamptz default now(), created timestamptz default now(),
      finished timestamptz, started timestamptz);
    create index dispatch on jobs(status,due);
    create table ledger(
      uid uuid references users not null, job uuid references jobs not null,
      event text not null, created timestamptz default now(), primary key(job,event));
    grant select,insert on users,jobs,ledger to web;
    grant update(held) on users to web;
    grant select on users,jobs,ledger to runner;
    grant update(balance,held) on users to runner;
    grant update on jobs to runner;
    grant insert on ledger to runner;
    """)
    for table in ['jobs','ledger']:
        op.execute(f"""alter table {table} enable row level security;
          create policy own on {table} to web using(uid=nullif(current_setting('app.uid',true),'')::uuid);
          create policy service on {table} to runner using(true)""")
