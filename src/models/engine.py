from sqlalchemy_utils import create_database, database_exists
from src.config import settings
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker

# if not database_exists(settings.database_url_psycopg):
#
#     create_database(settings.database_url_psycopg)
#
# engine = create_engine(settings.database_url_psycopg, echo=False)
# session = sessionmaker(engine)



def get_engine(for_testing = False):
    if for_testing:
        ext = "_test"
    else:
        ext = ""
    if not database_exists(settings.database_url_psycopg+ext):
        create_database(settings.database_url_psycopg+ext)

    engine = create_async_engine(settings.database_url_asyncpg+ext, echo=False,
                             pool_size=5,
                             max_overflow=20, pool_timeout=30,)
    return engine

def get_session(for_testing = False):
    engine = get_engine(for_testing)
    session = async_sessionmaker(engine, expire_on_commit=False,
    autoflush=False)
    return session, engine