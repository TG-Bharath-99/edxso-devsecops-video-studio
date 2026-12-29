import uuid,secrets,os
from concurrent.futures import ThreadPoolExecutor
import httpx,pytest
from common import db,query
from worker import settle,reconcile,render,publish

BASE="http://edxso-check-api:8000/api/" if os.getenv("ISOLATED_CHECK")=="1" else "http://api:8000/api/"


def account():
    client=httpx.Client(base_url=BASE,headers={"X-Studio":"1"})
    data=dict(name="demo"+uuid.uuid4().hex,password=secrets.token_hex(16))
    for route in ("register","login"):
        client.post(route,json=data).raise_for_status()
    return client


def send(c,key=None,brief="Demo"):
    return c.post("generate",json=dict(product="Lamp",brief=brief),
                  headers={"Idempotency-Key":str(key or uuid.uuid4())})


def test_isolation():
    a,b=account(),account()
    j=send(a).json()["id"]
    for suffix in ("","/artifact","/preview","/retry"):
        path="jobs/"+j+suffix
        assert (b.post(path) if suffix=="/retry" else b.get(path)).status_code==404
    assert b.get("jobs").json()["jobs"]==[]
    assert b.get("monitor").status_code==403
    assert httpx.get(BASE+"jobs").status_code==401
    a.post("logout")
    assert a.get("jobs").status_code==401


def test_concurrency():
    c=account()
    key=uuid.uuid4()
    with ThreadPoolExecutor(12) as pool:
        assert len(set(pool.map(lambda _:send(c,key).json()["id"],range(6))))==1
        codes=list(pool.map(lambda _:send(c).status_code,range(14)))
    assert codes.count(402)==5
    assert c.get("jobs").json()["available"]==0


@pytest.mark.parametrize("ok",[True,False])
def test_recovery(ok):
    c=account()
    key=send(c,brief="Demo" if ok else "[fail]").json()["id"]
    with db.begin() as conn:
        query(conn,"update jobs set status='processing',attempt=1,due=now()-interval '1 second' where id=:k",k=key)
    reconcile(key)
    settle(key,1,True)
    assert c.get("jobs/"+key).json()["status"]=="pending"
    with db.begin() as conn:
        query(conn,"update jobs set status='processing',attempt=3 where id=:k",k=key)
    settle(key,3,ok)
    settle(key,3,ok)
    render.run(key)
    state=c.get("jobs").json()
    assert state["reserved"]==0 and state["available"]==10-int(ok)
    assert len(state["ledger"])==2
    if not ok:
        assert len({c.post("jobs/"+key+"/retry").json()["id"] for _ in range(2)})==1
    else:
        assert c.get("jobs/"+key+"/artifact").status_code==200
        part=c.get("jobs/"+key+"/preview",headers={"Range":"bytes=0-15"})
        assert part.status_code==206 and part.content.startswith(bytes.fromhex("1a45dfa3"))


def test_abandonment():
    c=account()
    key=send(c).json()["id"]
    with db.begin() as conn:
        query(conn, """update jobs set status='pending',created=now()-interval '31 minutes',
              due=now()+interval '5 minutes' where id=:k""", k=key)
    reconcile(key)
    reconcile(key)
    state=c.get("jobs").json()
    assert state["jobs"][0]["status"]=="failed"
    assert state["available"]==10 and state["reserved"]==0
    assert [e['event'] for e in state["ledger"]].count("released")==1


def test_validation_and_session():
    c=account()
    assert send(c,brief="  ").status_code==422
    assert c.post("generate",json={"product":"Lamp","brief":"Test"}).status_code==422
    cookies=dict(c.cookies)
    assert c.post("logout").status_code==200
    assert httpx.get(BASE+"jobs",cookies=cookies).status_code==401


def test_publish_failure(monkeypatch):
    c=account()
    key=send(c).json()["id"]
    def offline(**kwargs):
        raise ConnectionError("Synthetic queue failure")
    monkeypatch.setattr(render,"apply_async",offline)
    with db.begin() as conn:
        query(conn,"update jobs set status='pending',ready=now()+interval '4 seconds',due=now()+interval '4 minutes' where id=:k",k=key)
    publish(key)
    with db.begin() as conn:
        row=query(conn,"select status,due between now()+interval '2 seconds' and now()+interval '6 seconds' retry from jobs where id=:k",k=key).one()
    assert row.status=="pending" and row.retry
    assert c.get("jobs").json()["reserved"]==1


def test_login_challenge():
    from common import cache
    client=httpx.Client(base_url=BASE,headers={"X-Studio":"1"})
    body=dict(name="demo"+uuid.uuid4().hex,password=secrets.token_hex(20))
    client.post("register",json=body).raise_for_status()
    failure_key="login-failures:"+body["name"]
    cache.setex(failure_key,60,3)
    response=client.post("login",json=body)
    assert response.status_code==403
    task=response.json()["detail"]
    key="challenge:"+body["name"]+":"+task["id"]
    answer=cache.get(key).decode()
    response=client.post("login",json=dict(body,challenge=task["id"],answer=answer))
    assert response.status_code==200
    assert not cache.exists(key,failure_key)
