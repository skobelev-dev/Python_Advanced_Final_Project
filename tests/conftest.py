import time

import pytest
from sqlalchemy import text

from src.models import get_session
from src.services.db_init import init_users

_, engine = get_session(for_testing=True)


@pytest.fixture(scope="function", autouse=True)
async def reset_and_seed_db():
    """
    Фикстура для очистки и подготовки базы перед каждым тестом.
    Подходит, если ваша функция обнуления/заполнения асинхронная.
    """
    # Очистка базы, удаление данных
    await init_users(test_db=True)

    yield

@pytest.fixture
async def ac():
    from httpx import AsyncClient
    from httpx import ASGITransport
    from src.app import app, s_dept, get_session
    app.dependency_overrides[get_session] = s_dept


    async with AsyncClient(transport=ASGITransport(app=app, raise_app_exceptions=False),
                           base_url="http://127.0.0.1/api",
                           headers={"Api-key": "test"},
                           ) as async_client:

        yield async_client


async def gn(table_name: str):
    async def wrapper():
        async with engine.connect() as c:
            res = await c.execute(text(f'select count(*) from {table_name}'))
            num = res.scalar()

            return num
    return wrapper


@pytest.fixture
async def gnt():
    _ = await gn('tweets')
    yield _

@pytest.fixture
async def gnf():
    _ = await gn('followers_table')
    yield _

@pytest.fixture
async def gnl():
    _ = await gn('likes_on_tweets')
    yield _