from httpx import ASGITransport, AsyncClient
import pytest
from src.app import app


@pytest.mark.asyncio
async def test_get_books():
	async with AsyncClient(transport=ASGITransport(
			app=app,
    ),
	base_url="http://") as ac:
		response = await ac.get("/books")