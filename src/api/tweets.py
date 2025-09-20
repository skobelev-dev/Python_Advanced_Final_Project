from fastapi import APIRouter, HTTPException, Header
from starlette import status

from src import services
from src.api.config import DEP

from src.schemas import TweetAddSchema, TweetSchema, ResponseSchema, TweetsSchema

tweet_router = APIRouter()

@tweet_router.post("/api/tweets" ,summary="Создать твит",  tags=["Твиты 📄"], status_code=201)
async def add_tweet(tweet: TweetAddSchema, api_key: str = DEP) -> TweetSchema:
    tweet_data = tweet.tweet_data
    tweet_media_ids = tweet.tweet_media_ids
    try:
        num = services.TweetService.create_tweet(tweet_data, api_key, tweet_media_ids)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    return TweetSchema(tweet_id=num, result=True)


@tweet_router.post("/api/tweets/{id}/likes" ,summary="Поставить лайк на твит",  tags=["Твиты 📄"], status_code=201)
async def add_like_on_tweet(id: int, api_key: str = DEP) -> ResponseSchema:
    result = services.TweetService.add_like(id, api_key)
    if result:
        return ResponseSchema(result=result)
    data = ResponseSchema(result=result).model_dump()
    data["msg"] = 'No such user or tweet in db'
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=data)


@tweet_router.delete("/api/tweets/{id}/likes" ,summary="Убрать лайк на твит",  tags=["Твиты 📄"], status_code=200)
async def delete_like_on_tweet(id: int, api_key: str = DEP) -> ResponseSchema:
    result = services.TweetService.delete_like(id, api_key)
    if result:
        return ResponseSchema(result=result)
    data = ResponseSchema(result=result).model_dump()
    data["msg"] = 'No such user or tweet in db'
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=data)


@tweet_router.get("/api/tweets" ,
         summary="Список твитов пользователей на которых подписан user",
         tags=["Твиты 📄"], status_code=200)
async def get_tweets(api_key: str = DEP) -> TweetsSchema:
    res = services.UserService.show_tweets_for_user(api_key)
    return TweetsSchema(**res)