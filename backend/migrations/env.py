import os
from sqlalchemy import create_engine
from alembic import context
with create_engine(os.environ['DB']).begin() as conn:
    context.configure(connection=conn)
    context.run_migrations()
