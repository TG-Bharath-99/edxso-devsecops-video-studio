from common import query,db
from sqlalchemy.exc import ProgrammingError
import pytest

def test_web_role():
    with db.begin() as c:
        info=query(c,"""select current_user,rolsuper,rolbypassrls,
            has_table_privilege('jobs','delete') can_delete,
            has_column_privilege('users','balance','update') can_mint
            from pg_roles where rolname=current_user""").one()
        print(dict(info))
        assert tuple(info.values())==('web',False,False,False,False)
        assert not query(c,"select * from jobs").first()
        assert not query(c,"select id from users").first()
        uid=query(c,"select gen_random_uuid() id").one().id
        query(c,"select set_config('app.uid',:u,true)",u=str(uid))
        assert not query(c,"select * from jobs where uid<>:u",u=uid).first()
        assert not query(c,"select * from ledger where uid<>:u",u=uid).first()
    with pytest.raises(ProgrammingError),db.begin() as c:
        query(c,"update users set balance=balance where false")
