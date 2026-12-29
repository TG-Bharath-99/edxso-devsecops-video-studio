import os,time,jwt,uuid,secrets
from fastapi import FastAPI,Request,Response,HTTPException,Depends,Header
from pydantic import BaseModel,Field
from argon2 import PasswordHasher
from argon2.exceptions import VerificationError
from prometheus_client import Counter,Histogram,generate_latest
from common import db,query,cache,log
from redis.asyncio import Redis
from redis.exceptions import RedisError

limits=Redis(host='redis',db=1,socket_timeout=2)
from sqlalchemy import text
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse, FileResponse

api=FastAPI(openapi_url=None,redirect_slashes=False)
secret=os.environ['SIGNING']
ph=PasswordHasher(memory_cost=19456,time_cost=2,parallelism=1)
dummy=ph.hash(os.urandom(32))
requests=Counter("studio_requests","Responses",["code"])
for code in (200,202,401,403,429,500):
    requests.labels(str(code))
latency=Histogram("studio_seconds","Request time")


@api.exception_handler(RequestValidationError)
async def invalid(request,exc):
    return JSONResponse({"detail":"Invalid fields. Use a 3-40 character username, 12-128 character password and nonempty product details."},422)


@api.middleware("http")
async def audit(r:Request,call_next):
    rid=str(uuid.uuid4())
    r.state.rid=rid
    start=time.monotonic()
    path=r.url.path
    if path.startswith("/api/"):
        auth=path in ("/api/login","/api/register")
        key=f"limit:{r.headers.get('x-real-ip',r.client.host)}:{auth}:{int(time.time()/60)}"
        try:
            count,_=await limits.pipeline().incr(key).expire(key,65,nx=True).execute()
        except RedisError:
            count=None
        if count is None:
            res=JSONResponse({"detail":"Service unavailable"},503)
        elif count>(125 if auth else 600):
            res=Response('{"detail":"Rate limit reached"}',429,media_type="application/json")
        elif r.method=="POST" and r.headers.get('x-studio')!='1':
            res=Response(status_code=403)
        else:
            try:
                res=await call_next(r)
            except Exception:
                log(request=rid,event="internal_error")
                res=JSONResponse({"detail":"Unable to process request"},500)
        requests.labels(str(res.status_code)).inc()
        latency.observe(time.monotonic()-start)
        log(request=rid,status=res.status_code,route=getattr(r.scope.get("route"),"path","unknown"))
    else:
        res=await call_next(r)
    res.headers["X-Request-ID"]=rid
    res.headers["Cache-Control"]="no-store"
    return res


class Credentials(BaseModel):
    name:str=Field(pattern="^[a-zA-Z0-9_]{3,40}$")
    password:str=Field(min_length=12,max_length=128)


class Login(Credentials):
    challenge:uuid.UUID|None=None
    answer:str=Field(default="",max_length=3)


def require_challenge(body:Login):
    failures="login-failures:"+body.name
    if int(cache.get(failures) or 0)<3:
        return failures
    if body.challenge:
        expected=cache.getdel(f"challenge:{body.name}:{body.challenge}")
        if expected and expected.decode()==body.answer:
            return failures
    left,right=secrets.randbelow(8)+2,secrets.randbelow(8)+2
    key=uuid.uuid4()
    cache.setex(f"challenge:{body.name}:{key}",90,str(left+right))
    raise HTTPException(403,{"question":f"What is {left} + {right}?","id":str(key)})


class Product(BaseModel):
    product:str=Field(min_length=1,max_length=80,pattern=r"\S")
    brief:str=Field(min_length=1,max_length=500,pattern=r"\S")


@api.post("/api/register")
def register(body:Credentials):
    if body.name.startswith("probe_"):
        raise HTTPException(409,"Reserved name")
    with db.begin() as c:
        if not c.execute(text("insert into users(name,hash) values(:n,:h) on conflict do nothing"),
                     dict(n=body.name,h=ph.hash(body.password))).rowcount:
            raise HTTPException(409,"Name already taken")
    return {"created":True}


@api.post("/api/login")
def login(body:Login,response:Response):
    failures=require_challenge(body)
    with db.begin() as c:
        row=query(c,"select id,hash from authenticate(:n)",n=body.name).first()
    try:
        ph.verify(row.hash if row else dummy,body.password)
    except VerificationError:
        cache.pipeline().incr(failures).expire(failures,300,nx=True).execute()
        raise HTTPException(401,"Invalid credentials")
    if not row:
        raise HTTPException(401,"Invalid credentials")
    cache.delete(failures)
    token=jwt.encode(dict(sub=str(row.id),exp=int(time.time())+3600,jti=uuid.uuid4().hex),secret,algorithm="HS256")
    response.set_cookie("session",token,httponly=True,samesite="strict",max_age=3600,
                        secure=os.getenv("HTTPS")=="1")
    return {"name":body.name}


def identity(request:Request):
    try:
        claims=jwt.decode(request.cookies.get("session",""),secret,algorithms=["HS256"])
    except jwt.InvalidTokenError:
        raise HTTPException(401,"Sign in again")
    if cache.exists(claims["jti"]):
        raise HTTPException(401,"Session ended")
    key="account:"+claims["sub"]
    if request.method=="GET":
        count,_=cache.pipeline().incr(key).expire(key,60,nx=True).execute()
        if count>45:
            raise HTTPException(429,"Account read limit reached")
    return claims


@api.post("/api/logout")
def logout(response:Response,user=Depends(identity)):
    cache.setex(user["jti"],3600,"1")
    response.delete_cookie("session")
    return {"ok":True}


def scoped(user=Depends(identity)):
    with db.begin() as c:
        query(c,"select set_config('app.uid',:u,true)",u=user["sub"])
        yield c,user["sub"]


def find(ctx,key):
    c,u=ctx
    j=query(c,"select id,product,brief,status,attempt,created,started,finished from jobs where id=:k and uid=:u",k=key,u=u).first()
    if not j:
        raise HTTPException(404,"Job unavailable")
    return j


@api.get("/api/jobs")
def history(ctx=Depends(scoped,scope='function')):
    c,u=ctx
    return dict(query(c,"select name,balance-held available,held reserved from users where id=:u",u=u).one(),
        jobs=query(c,"select id,product,status,attempt,created,started,finished from jobs where uid=:u order by created desc limit 50",u=u).all(),
        ledger=query(c,"select job,event,created from ledger where uid=:u order by created desc limit 100",u=u).all())


@api.get("/api/jobs/{key}")
def job(key:uuid.UUID,ctx=Depends(scoped,scope='function')):
    return find(ctx,key)


@api.get("/api/jobs/{key}/artifact")
def artifact(key:uuid.UUID,ctx=Depends(scoped,scope='function')):
    j=find(ctx,key)
    if j.status!="completed":
        raise HTTPException(409,"Still unavailable")
    return Response("Simulated video • "+j.product+"\n"+j.brief,media_type="text/plain")


@api.get("/api/jobs/{key}/preview")
def preview(key:uuid.UUID,ctx=Depends(scoped,scope='function')):
    if find(ctx,key).status!="completed":
        raise HTTPException(409,"Preview unavailable")
    return FileResponse("/app/sample.webm",media_type="video/webm")


def reserve(ctx,product,brief,idem,rid):
    c,u=ctx
    account=query(c,"select balance-held credits from users where id=:u for update",u=u).one()
    prior=query(c,"select id,product,brief from jobs where uid=:u and idem=:i",u=u,i=idem).first()
    if prior:
        if (prior.product,prior.brief)!=(product,brief):
            raise HTTPException(409,"Idempotency conflict")
        return {"id":prior.id}
    if account.credits<1:
        raise HTTPException(402,"No available credits")
    key=query(c,"insert into jobs(uid,product,brief,idem) values(:u,:p,:b,:i) returning id",
              u=u,p=product,b=brief,i=idem).one().id
    query(c,"update users set held=held+1 where id=:u",u=u)
    query(c,"insert into ledger(uid,job,event) values(:u,:j,'reserved')",u=u,j=key)
    log(request=rid,job=str(key))
    return {"id":key}


@api.post("/api/generate",status_code=202)
def generate(body:Product,r:Request,idempotency_key:uuid.UUID=Header(),ctx=Depends(scoped,scope='function')):
    return reserve(ctx,body.product,body.brief,idempotency_key,r.state.rid)


@api.post("/api/jobs/{key}/retry",status_code=202)
def retry(key:uuid.UUID,r:Request,ctx=Depends(scoped,scope='function')):
    j=find(ctx,key)
    if j.status!="failed":
        raise HTTPException(409,"Only failed jobs can retry")
    return reserve(ctx,j.product,j.brief,uuid.uuid5(key,"retry"),r.state.rid)


@api.get("/api/monitor")
def monitor(ctx=Depends(scoped,scope='function')):
    c,u=ctx
    if not query(c,"select 1 from users where id=:u and name='probe_monitor'",u=u).first():
        raise HTTPException(403,"Monitor role required")
    return {"role":"monitor"}


@api.get("/health")
def health():
    with db.connect() as c:
        query(c,"select 1 from jobs limit 1")
    return {"ok":cache.ping()}


@api.get("/metrics")
def metrics():
    return Response(generate_latest(),media_type="text/plain")
