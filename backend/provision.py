from common import db,query
from argon2 import PasswordHasher
import os,time

secret_hash=PasswordHasher().hash(os.environ["PROBE"])
while True:
    with db.begin() as c:
        query(c,"select monitor_cleanup(:h)",h=secret_hash)
    secret_hash=None
    time.sleep(60)
