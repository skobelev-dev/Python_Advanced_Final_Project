import json
import os.path
import pathlib

import pytest

from src.schemas import ResponseSchema, TweetSchema, TweetsSchemaPathEdition


@pytest.mark.parametrize("img_ids", [[], [1], [1, 2]])
@pytest.mark.asyncio
async def test_create_and_delete_tweet(img_ids, ac, gnt):
    print()
    # async with AsyncClient(transport=ASGITransport(app=app), base_url="http://127.0.0.1/api") as ac:
    tweet_count_start = await gnt()
    print(f"{tweet_count_start=}")
    data = {"tweet_data": "string1", "tweet_media_ids": img_ids}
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
    print(f"{lines_count_start=}")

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
    assert rep1 and rep2


@pytest.mark.asyncio
async def test_like_unlike(ac, gnl):
    i = 1
    lines_count_start = await gnl()
    print(f"{lines_count_start=}")

    response1 = await ac.post(f"/tweets/{i}/likes")
    print(f"{response1.json()=}")
    assert response1.status_code == 201
    tweet_count_now = await gnl()
    print(tweet_count_now)
    assert tweet_count_now - lines_count_start == 1

    rep1 = ResponseSchema(**response1.json())
    response2 = await ac.delete(f"/tweets/{i}/likes")
    assert response2.status_code == 200
    tweet_count_end = await gnl()
    assert tweet_count_end == lines_count_start
    rep2 = ResponseSchema(**response2.json())
    assert rep1 and rep2


@pytest.mark.asyncio
async def test_get_sorted_tweets(ac, gnt, gnl):
    async def send_tweets():
        tweet_count_start = await gnt()
        print(f"{tweet_count_start=}")
        responses = []
        for count in range(3):

            data = {"tweet_data": f"string{count}", "tweet_media_ids": []}
            response = await ac.post(
                "/tweets",
                json=data,
                headers={"Api-key": "c25b724ebe8d1ad71c2bd553d31a5760"},
            )
            responses.append(response)
            assert response.status_code == 201

            lines_count_start = await gnl()
            print(f"{lines_count_start=}")

        tweet_count_now = await gnt()
        assert tweet_count_now - tweet_count_start == 3

    await send_tweets()
    rep1 = await ac.post(f"/tweets/{1}/likes")

    rep1 = ResponseSchema(**rep1.json())
    assert rep1
    resp = await ac.get("/tweets")
    data = TweetsSchemaPathEdition(**resp.json())
    assert data
    for index, tweet in enumerate(data.tweets):
        if index == 0:
            assert tweet.likes
        else:
            assert not tweet.likes

    print(f"resp.json()= {json.dumps(resp.json(), ensure_ascii=False, indent=4)}")


@pytest.mark.asyncio
async def test_to_rise_exception(ac):
    response1 = await ac.get("/exc_test")
    assert response1.status_code == 500
    print(response1.json())
    assert response1.json() == {
        "code": 500,
        "msg": "Internal Server Error",
        "result": False,
        "error_type": "<class 'Exception'>",
        "error_message": "meow",
    }


@pytest.mark.asyncio
async def test_exception(ac):
    with pathlib.Path(
        os.path.join(
            pathlib.Path(__file__).parent.parent,
            "src",
            "static",
            "pictures",
            "test_image.jpg",
        )
    ).open("rb") as f:
        response1 = await ac.post(
            "/medias", files={"file": ("test_image.jpg", f, "image/jpeg")}
        )
    assert response1.status_code == 201
    print(response1.json())
    assert response1.json() == {"media_id": 3, "result": True}
    with pathlib.Path(
        os.path.join(
            pathlib.Path(__file__).parent.parent,
            "src",
            "static",
            "pictures",
            "bigJax.png",
        )
    ).open("rb") as f:
        response1 = await ac.post(
            "/medias", files={"file": ("bigJax.png", f, "image/png")}
        )
    assert response1.status_code == 415
