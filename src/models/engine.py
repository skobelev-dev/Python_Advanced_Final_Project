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

def check_db():
    if not database_exists(settings.database_url_psycopg):
        create_database(settings.database_url_psycopg)

engine = create_async_engine(settings.database_url_asyncpg, echo=False)
session = async_sessionmaker(engine)