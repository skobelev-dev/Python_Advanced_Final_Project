from sqlalchemy.orm import joinedload, selectinload

from src.models import session, Tweet, Picture, User
from sqlalchemy import select, text, case, and_



class TweetService:
    @staticmethod
    async def create_tweet(tweet_data: str, api_key: str, tweet_media_ids: list[int]) -> int:
        """Создание нового твита"""
        async with session() as s:

            tweet = Tweet(tweet_data=tweet_data, api_key=api_key)
            s.add(tweet)
            await s.flush()

            pictures_query = select(Picture).where(Picture.id.in_(tweet_media_ids))
            res = await s.execute(pictures_query)
            pictures = res.scalars().all()
            if (not pictures) and tweet_media_ids:
                raise ValueError(f'No such media with id: {tweet_media_ids}')
            p = await tweet.awaitable_attrs.pictures
            p.extend(pictures)
            await s.commit()
            await s.refresh(tweet)
            return tweet.id

    @staticmethod
    async def del_tweet(api_key: str, tweet_id: int) -> bool:
        """Создание нового твита"""
        async with session() as s:
            res = await s.execute(select(Tweet).filter_by(api_key=api_key, id=tweet_id))
            tweet = res.scalar_one_or_none()
            if tweet is None:
                raise ValueError(f'tweet with id {id=} not found')
            await s.delete(tweet)
            await s.commit()
            return True

    @staticmethod
    async def add_like(id:int, api_key: str) -> bool:
        """Создание лайка на твит"""
        async with session() as s:

            user = await s.get(User, api_key)
            tweet = await s.get(Tweet, id)
            if user and tweet:
                u_liked = await tweet.awaitable_attrs.users_liked
                u_liked.add(user)
                await s.commit()
                return True
            return False

    @staticmethod
    async def delete_like(id:int, api_key: str) -> bool:
        """Удаление лайка на твит"""
        async with session() as s:
            user = await s.get(User, api_key)
            tweet = await s.get(Tweet, id)
            if user and tweet:
                u_liked = await tweet.awaitable_attrs.users_liked
                u_liked.discard(user)
                await s.commit()
                return True
            return False

    @staticmethod
    async def show_tweets_for_user_sorted_by_likes(api_key: str):
        """Формируем ленту из твитов по кол-ву лайков на них"""
        async with session() as s:

            query1 = text("SELECT tweet_id from likes_on_tweets group by tweet_id order by count(*) desc limit 30")
            query2 = text("SELECT tweets.id from tweets limit 60")
            res1 = await s.execute(query1)
            ids = res1.scalars().all()
            res2 = await s.execute(query2)
            ids2 = res2.scalars().all()

            ids.extend(list(set(ids2).difference(set(ids))))

            order_case = case(
                {id_: index for index, id_ in enumerate(ids)},
                value=Tweet.id
            )

            data = {
                "result": True,
                "tweets": []
            }

            print(ids)

            if not ids:
                return data

            res = await s.execute(select(Tweet)
            .filter(and_(Tweet.id.in_(ids), Tweet.api_key != api_key))
            .order_by(order_case)  # сортируем в соответствии с порядком в ids
            .options(
                joinedload(Tweet.user).load_only(User.id, User.username),
                selectinload(Tweet.pictures).load_only(Picture.path),
                selectinload(Tweet.users_liked).load_only(User.id, User.username)
            ))
            tweets = res.scalars().all()

            print(f'{tweets=}')

            for tweet in tweets:
                author = {
                    "id": tweet.user.id,
                    "name": tweet.user.username
                }
                tweet_data = {
                    "id": tweet.id,
                    "content": tweet.tweet_data,
                    "attachments": [p.path for p in tweet.pictures],
                    "author": author,
                    "likes": [{"user_id": u.id, "name": u.username} for u in tweet.users_liked]
                }
                data["tweets"].append(tweet_data)

            # for following in his_followings:
            #     author = {
            #         "id": following.id,
            #         "name": following.username
            #     }
            #     for tweet in following.tweets:
            #         tweet_data = {
            #             "id": tweet.id,
            #             "content": tweet.tweet_data,
            #             "attachments": [p.path for p in tweet.pictures],
            #             "author": author,
            #             "likes": [{"user_id": u.id, "name": u.username} for u in tweet.users_liked]
            #         }
            #         data["tweets"].append(tweet_data)

            return data