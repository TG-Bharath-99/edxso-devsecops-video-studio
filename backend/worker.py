from common import db, cache, query, log
import os, time
from celery import Celery
from celery.signals import setup_logging

@setup_logging.connect
def keep_json(**kwargs):
    import logging
    logging.basicConfig(level=logging.ERROR)


app = Celery("studio", broker="redis://redis:6379/0")
app.conf.update(task_ignore_result=True, worker_prefetch_multiplier=1,
                task_acks_late=True, task_time_limit=110, broker_connection_timeout=3)
delay = int(os.getenv("SECONDS_PER_JOB","30"))
assert 30 <= delay <= 90


def finish(c,j,ok,expired=False):
    if not expired and not ok and j.attempt < 3:
        query(c,"update jobs set status='pending',ready=now()+:s*interval '1 second',due=now()+:s*interval '1 second' where id=:id",
              s=2**j.attempt,id=j.id)
        return
    state,event = ("completed","charged") if ok else ("failed","released")
    query(c,"update jobs set status=:s,finished=now() where id=:id",s=state,id=j.id)
    query(c,"update users set held=held-1,balance=balance-:cost where id=:uid",cost=int(ok),uid=j.uid)
    query(c,"insert into ledger(uid,job,event) values(:u,:j,:e)",u=j.uid,j=j.id,e=event)
    log(job=str(j.id),state=state)


def settle(key,attempt,ok):
    with db.begin() as c:
        j=query(c,"select * from jobs where id=:id and status='processing' and attempt=:a for update",
                id=key,a=attempt).first()
        if j:
            finish(c,j,ok)


@app.task(name='studio.render')
def render(key):
    with db.begin() as c:
        j=query(c,"""update jobs set status='processing',attempt=attempt+1,started=now(),
          due=now()+interval '120 seconds' where id=:id and status='pending'
          and ready<=now()
          returning *""",id=key).first()
    if j:
        log(job=key,attempt=j.attempt)
        time.sleep(delay)
        settle(key,j.attempt,j.brief!="[fail]")


def reconcile(target=None):
    with db.begin() as c:
        for j in query(c,"""select * from jobs where (cast(:target as uuid) is null or id=:target) and ((status='processing' and due<=now())
            or (status='pending' and created<now()-interval '30 minutes'))
            for update skip locked""",target=target).all():
            finish(c,j,False,j.status=="pending")
        rows=query(c,"""update jobs set due=now()+interval '4 minutes'
            where status='pending' and ready<=now() and due<=now() and (cast(:target as uuid) is null or id=:target) returning id""",target=target).all()
    for row in rows:
        publish(row.id)


def publish(key):
    """Send a leased job. A broker outage must not consume the reservation."""
    try:
        render.apply_async(args=[str(key)],retry=False)
    except Exception:
        log(job=str(key),state="publish_error")
        with db.begin() as c:
            query(c,"update jobs set due=now()+interval '5 seconds' where id=:id and status='pending'",id=key)


if __name__=="__main__":
    while True:
        reconcile()
        cache.setex('dispatch',30,1)
        time.sleep(1)
