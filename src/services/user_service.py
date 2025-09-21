from sqlalchemy.orm import selectinload

from src.models import session, User, Tweet, Picture, engine
from sqlalchemy import select

class UserService:
    @staticmethod
    async def follow_on(id: int, api_key: str) -> bool:
        """Подписка на пользователя"""
        async with session() as s:
            res1 = await s.execute(select(User).filter_by(api_key=api_key))
            new_follower = res1.scalar_one_or_none()
            res2 = await s.execute(select(User).filter_by(id=id))
            following = res2.scalar_one_or_none()
            if new_follower and following:
                followers = await following.awaitable_attrs.followers
                followers.add(new_follower)
                await s.commit()
                return True
            return False

    @staticmethod
    async def unfollow(id: int, api_key: str) -> bool:
        """Отписка от пользователя"""
        async with (session() as s):
            old_follower = await s.get(User, api_key)
            res = await s.execute(select(User).filter_by(id=id))
            following = res.scalar_one_or_none()
            if old_follower and following:
                followers = await following.awaitable_attrs.followers
                followers.discard(old_follower)
                await  s.commit()
                return True
            return False

    @staticmethod
    async def show_users_friends_tweets_for_user(api_key: str):
        """Формируем ленту из твитов для юзера, 3 твита с каждого друга"""

        async with (session() as s):
            engine.echo = True
            # our_user = s.execute(
            #     select(User).filter_by(api_key=api_key)).scalar_one_or_none()

            res = await s.execute(
                select(User)
                .filter_by(api_key=api_key)
                .options(
                    selectinload(User.follow).load_only(User.id, User.username).options(
                        selectinload(User.tweets).load_only(Tweet.id, Tweet.tweet_data).options(
                            selectinload(Tweet.pictures).load_only(Picture.path),
                            selectinload(Tweet.users_liked).load_only(User.id, User.username)
                        )
                    )
                )
            )
            our_user = res.scalar_one_or_none()

            his_followings = our_user.follow

            data = {
                "result": True,
                "tweets": []
            }

            for following in his_followings:
                author = {
                    "id": following.id,
                    "name": following.username
                }
                for tweet in following.tweets:
                    tweet_data = {
                        "id": tweet.id,
                        "content": tweet.tweet_data,
                        "attachments": [p.path for p in tweet.pictures],
                        "author": author,
                        "likes": [{"user_id": u.id, "name": u.username } for u in tweet.users_liked]
                    }
                    data["tweets"].append(tweet_data)
            engine.echo = False
            return data



    @staticmethod
    async def me(api_key: str):
        """Информация о текущем пользователе"""
        async with session() as s:

            res = await s.execute(select(User).filter_by(api_key=api_key))
            me = res.scalar_one_or_none()

            data = {
                "result": True,
                "user": {
                    "id": me.id,
                    "name": me.username,
                    "followers": [{"id": u.id, "name": u.username} for u in await me.awaitable_attrs.followers],
                    "following": [{"id": u.id, "name": u.username} for u in await me.awaitable_attrs.follow]
                }
            }


            return data


    @staticmethod
    async def other(id: int) -> dict | None:
        """Информация о другом пользователе"""
        async with (session() as s):
            res = await s.execute(select(User)
                                  .options(
                selectinload(User.followers)
                .load_only(User.id, User.username),
                selectinload(User.follow)
                .load_only(User.id, User.username)
            ).filter_by(id=id))
            other = res.scalar_one_or_none()
            if other:
                data = {
                    "result": True,
                    "user": {
                        "id": other.id,
                        "name": other.username,
                        "followers": [{"id": u.id, "name": u.username} for u in other.followers],
                        "following": [{"id": u.id, "name": u.username} for u in other.follow]
                    }
                }

                return data
            return None