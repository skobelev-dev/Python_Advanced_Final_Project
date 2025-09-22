from fastapi import APIRouter, HTTPException
from starlette import status
from pydantic import ValidationError
from src import services
from src.api.config import DEP, SDEP

from src.schemas import TweetAddSchema, TweetSchema, ResponseSchema, TweetsSchema, TweetsSchemaPathEdition

tweet_router = APIRouter()

@tweet_router.post("/api/tweets" ,summary="Создать твит",  tags=["Твиты 📄"], status_code=201)
async def add_tweet(tweet: TweetAddSchema, api_key: str = DEP, s = SDEP) -> TweetSchema:
    tweet_data = tweet.tweet_data
    tweet_media_ids = tweet.tweet_media_ids
    try:
        num = await services.TweetService.create_tweet(tweet_data, api_key, tweet_media_ids, s = s)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    return TweetSchema(tweet_id=num, result=True)

@tweet_router.delete("/api/tweets/{id}" ,summary="Удалить твит",  tags=["Твиты 📄"], status_code=200)
async def delete_tweet(id: int, api_key: str = DEP, s = SDEP) -> ResponseSchema:

    try:
        res = await services.TweetService.del_tweet(api_key, id, s = s)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    return ResponseSchema(result=res)


@tweet_router.post("/api/tweets/{id}/likes" ,summary="Поставить лайк на твит",  tags=["Твиты 📄"], status_code=201)
async def add_like_on_tweet(id: int, api_key: str = DEP, s = SDEP) -> ResponseSchema:
    result = await services.TweetService.add_like(id, api_key, s = s)
    if result:
        return ResponseSchema(result=result)
    data = ResponseSchema(result=result).model_dump()
    data["msg"] = 'No such user or tweet in db'
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=data)


@tweet_router.delete("/api/tweets/{id}/likes" ,summary="Убрать лайк на твит",  tags=["Твиты 📄"], status_code=200)
async def delete_like_on_tweet(id: int, api_key: str = DEP, s = SDEP) -> ResponseSchema:
    result = await services.TweetService.delete_like(id, api_key, s = s)
    if result:
        return ResponseSchema(result=result)
    data = ResponseSchema(result=result).model_dump()
    data["msg"] = 'No such user or tweet in db'
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=data)

# Если нужно чтобы лента формировалась по типу - выбери по 3 твита от пользователей на которых ты подписан
# @tweet_router.get("/api/tweets" ,
#          summary="Список твитов пользователей на которых подписан user",
#          tags=["Твиты 📄"], status_code=200)
# async def get_tweets(api_key: str = DEP) -> TweetsSchema:
#     res = services.UserService.show_users_friends_tweets_for_user(api_key)
#     return TweetsSchema(**res)

@tweet_router.get("/api/tweets" ,
         summary="Список твитов пользователей, отсортированные по популярности(твиты с большим кол-вом лайков выше)",
         tags=["Твиты 📄"], status_code=200)
async def get_tweets(api_key: str = DEP, s = SDEP) -> TweetsSchema:
    res = await services.TweetService.show_tweets_for_user_sorted_by_likes(api_key, s = s)
    if res is False:
        data = ResponseSchema(result=res).model_dump()
        data["msg"] = 'No such user or tweet in db'
        return data

    response = TweetsSchema(**res)
    return response
