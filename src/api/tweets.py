from fastapi import APIRouter, HTTPException
from starlette import status

from src import services
from src.api.config import DEP, SDEP
from src.logging_loguru import logger
from src.schemas import (ResponseSchema, TweetAddSchema, TweetSchema,
                         TweetsSchemaPathEdition)

tweet_router = APIRouter()


@tweet_router.post(
    "/api/tweets", summary="Создать твит", tags=["Твиты 📄"], status_code=201
)
async def add_tweet(tweet: TweetAddSchema, api_key: str = DEP, s=SDEP) -> TweetSchema:
    logger.info(f"Пользователь {api_key=} создает твит {tweet=}")
    tweet_data = tweet.tweet_data
    tweet_media_ids = tweet.tweet_media_ids
    try:
        num = await services.TweetService.create_tweet(
            tweet_data, api_key, tweet_media_ids, s=s
        )
        logger.debug(num)
    except ValueError as e:
        logger.exception(e)
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    return TweetSchema(tweet_id=num, result=True)


@tweet_router.delete(
    "/api/tweets/{id}", summary="Удалить твит", tags=["Твиты 📄"], status_code=200
)
async def delete_tweet(id: int, api_key: str = DEP, s=SDEP) -> ResponseSchema:
    logger.info(f"Пользователь {api_key=} удаляет твит {id=}")

    try:
        res = await services.TweetService.del_tweet(api_key, id, s=s)
        logger.debug(res)
    except ValueError as e:
        logger.exception(e)
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    return ResponseSchema(result=res)


@tweet_router.post(
    "/api/tweets/{id}/likes",
    summary="Поставить лайк на твит",
    tags=["Твиты 📄"],
    status_code=201,
)
async def add_like_on_tweet(id: int, api_key: str = DEP, s=SDEP) -> ResponseSchema:
    logger.info(f"Пользователь {api_key=} ставит лайк на твит {id=}")
    result = await services.TweetService.add_like(id, api_key, s=s)
    logger.debug(result)
    if result:
        return ResponseSchema(result=result)
    data = ResponseSchema(result=result).model_dump()
    data["msg"] = "No such user or tweet in db"
    logger.exception(data)
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=data)


@tweet_router.delete(
    "/api/tweets/{id}/likes",
    summary="Убрать лайк на твит",
    tags=["Твиты 📄"],
    status_code=200,
)
async def delete_like_on_tweet(id: int, api_key: str = DEP, s=SDEP) -> ResponseSchema:
    logger.info(f"Пользователь {api_key=} убирает лайк с твита {id=}")
    result = await services.TweetService.delete_like(id, api_key, s=s)
    logger.debug(result)
    if result:
        return ResponseSchema(result=result)
    data = ResponseSchema(result=result).model_dump()
    data["msg"] = "No such user or tweet in db"
    logger.exception(data)
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=data)


# Если нужно чтобы лента формировалась по типу - выбери по 3 твита от пользователей на которых ты подписан
# @tweet_router.get("/api/tweets" ,
#          summary="Список твитов пользователей на которых подписан user",
#          tags=["Твиты 📄"], status_code=200)
# async def get_tweets(api_key: str = DEP) -> TweetsSchema:
#     res = services.UserService.show_users_friends_tweets_for_user(api_key)
#     return TweetsSchema(**res)


@tweet_router.get(
    "/api/tweets",
    summary="Список твитов пользователей, отсортированные по популярности(твиты с большим кол-вом лайков выше)",
    tags=["Твиты 📄"],
    status_code=200,
)
async def get_tweets(api_key: str = DEP, s=SDEP) -> TweetsSchemaPathEdition:
    logger.info(f"Пользователь {api_key=} запрашивает твиты для своей ленты")
    res = await services.TweetService.show_tweets_for_user_sorted_by_likes(api_key, s=s)
    logger.debug(res)
    if res is False:
        data = ResponseSchema(result=res).model_dump()
        data["msg"] = "No such user or tweet in db"
        logger.exception(data)
        raise HTTPException(404, data)

    response = TweetsSchemaPathEdition(**res)
    return response
