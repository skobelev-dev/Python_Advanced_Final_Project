import asyncio
import os.path
from src.logging_loguru import logger

from sqlalchemy import select

from src.models import *  # noqa
from src.services.tweet_service import TweetService


async def init_users(test_db: bool = False, restart_db="no"):
    session, engine = get_async_session(test_db)
    engine, exist = engine
    logger.info(f"{exist=}")
    if test_db or not exist or restart_db == "yes":
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.drop_all)
            await conn.run_sync(Base.metadata.create_all)

        usernames = (
            "Никита Сиплый",
            "Алёна Мирная",
            "Бенедикт Банкомат",
            "Паша Вольный",
            "Владимир Богатырёв",
        )
        shortnames = (
            "@onikita667",
            "@solneshko11038",
            "@id625034681",
            "@samurai_148853",
            "@dimidrol0505",
        )
        api_keys = (
            "test",
            "e418487529b2c07a1e67bf93af01b08d",
            "e12508243b7392b423c4c6f4cd3baecc",
            "c25b724ebe8d1ad71c2bd553d31a5760",
            "2d2bd7a434ababe9bd12bc0b145dbbba",
        )

        async with session() as s:
            s.add_all(
                map(
                    lambda u_name, s_name, key: User(
                        api_key=key, username=u_name, shortname=s_name
                    ),
                    usernames,
                    shortnames,
                    api_keys,
                )
            )
            await s.commit()

        async with session() as s:
            for name in ("4f071486a3ec42b1c791e2e05150794b.jpeg", "jax.jpg"):
                path = os.path.join("static", "pictures", name)
                res = await s.execute(select(Picture.id).filter(Picture.path == path))

                exist = res.scalar_one_or_none()
                if not exist:

                    picture = Picture(path=path)
                    s.add(picture)
                    await s.commit()
            await TweetService.create_tweet(
                tweet_data="Тестовый твит",
                api_key="e418487529b2c07a1e67bf93af01b08d",
                tweet_media_ids=[1, 2],
                s=s,
            )


if __name__ == "__main__":
    asyncio.run(init_users(restart_db="yes"))
