from common import query,db,log
from worker import app
import time
from prometheus_client import Gauge,start_http_server

jobs=Gauge("studio_jobs","Jobs by state",["state"])
alive=Gauge("studio_worker","Celery responds")
duration=Gauge("studio_duration","Mean seconds from claim until completion")
start_http_server(9101)
while True:
    try:
        alive.set(int(bool(app.control.ping(timeout=1))))
        with db.begin() as c:
            for state in ["pending","processing","completed","failed"]:
                jobs.labels(state).set(query(c,"select count(*) n from jobs where status=:s",s=state).one().n)
            duration.set(query(c,"select coalesce(avg(extract(epoch from finished-started)),0) n from jobs where status='completed'").one().n)
    except Exception:
        alive.set(0)
        log(event="export_error")
    time.sleep(8)
