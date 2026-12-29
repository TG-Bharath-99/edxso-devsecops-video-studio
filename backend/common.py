import os, json
from sqlalchemy import create_engine, text
from redis import Redis

db = create_engine(os.environ["DB"], pool_pre_ping=True, hide_parameters=True)
cache = Redis(host="redis", db=1, socket_timeout=2)


def query(c, sql, **params):
    return c.execute(text(sql), params).mappings()


def log(**fields):
    print(json.dumps(fields), flush=True)
