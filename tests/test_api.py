import asyncio

from sqlalchemy import select, text

from src.models import engine
from httpx import ASGITransport, AsyncClient
import pytest
from src.app import app
from src.schemas import TweetSchema, ResponseSchema
import sys

# if sys.platform == "win32":
#     asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

@pytest.mark.parametrize("img_ids", [[], [1], [1, 2]])
@pytest.mark.asyncio
async def test_create_and_delete_tweet(img_ids, ac, gnt):
	print()
	# async with AsyncClient(transport=ASGITransport(app=app), base_url="http://127.0.0.1/api") as ac:
	tweet_count_start = await gnt()
	print(f'{tweet_count_start=}')
	data = {
		"tweet_data": "string1",
		"tweet_media_ids": img_ids
	}
	response1 = await ac.post("/tweets", json=data)
	assert response1.status_code == 201
	tweet_count_now = await gnt()
	assert tweet_count_now - tweet_count_start == 1

	tweet = TweetSchema(**response1.json())
	response2 = await ac.delete(f"/tweets/{tweet.tweet_id}")
	assert response2.status_code == 200
	tweet_count_end = await gnt()
	assert tweet_count_end == tweet_count_start
	rep = ResponseSchema(**response2.json())
	assert rep is not None

@pytest.mark.parametrize("i", (2, 3))
@pytest.mark.asyncio
async def test_follow_unfollow(ac, gnf, i):
	lines_count_start = await gnf()
	print(f'{lines_count_start=}')

	response1 = await ac.post(f"/users/{i}/follow")
	print(f"{response1.json()=}")
	assert response1.status_code == 201
	tweet_count_now = await gnf()
	print(tweet_count_now)
	assert tweet_count_now - lines_count_start == 1

	rep1 = ResponseSchema(**response1.json())
	response2 = await ac.delete(f"/users/{i}/follow")
	assert response2.status_code == 200
	tweet_count_end = await gnf()
	assert tweet_count_end == lines_count_start
	rep2 = ResponseSchema(**response2.json())
	assert (rep1, rep2)
