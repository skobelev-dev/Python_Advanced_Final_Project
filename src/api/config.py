from pathlib import Path

from fastapi import Depends, Header
from starlette.templating import Jinja2Templates

from src.models.engine import get_async_session

async_session, *_ = get_async_session()
async_session_for_testing, *_ = get_async_session(for_testing=True)

DEFAULT_API_KEY = "test"


def common_query_param(
    api_key: str = Header(
        alias="Api-key", examples=[DEFAULT_API_KEY], default=DEFAULT_API_KEY
    )
):
    return api_key


async def get_session():
    async with async_session() as s:
        yield s


async def get_session_for_testing():
    async with async_session_for_testing() as s:
        yield s


DEP = Depends(common_query_param)
SDEP = Depends(get_session)
# S_DEPT = Depends(get_session_for_testing)

templates = Jinja2Templates(directory=Path(__file__).parent.parent / "templates")

allowed_content_types = {"image/jpeg"}
