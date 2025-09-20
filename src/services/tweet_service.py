from src.models import session, Tweet, Picture, User
from sqlalchemy import select


class TweetService:
    @staticmethod
    def create_tweet(tweet_data: str, api_key: str, tweet_media_ids: list[int]) -> int:
        """Создание нового твита"""
        with session() as s:

            tweet = Tweet(tweet_data=tweet_data, api_key=api_key)
            s.add(tweet)
            s.flush()

            pictures_query = select(Picture).where(Picture.id.in_(tweet_media_ids))
            pictures = s.execute(pictures_query).scalars().all()
            if (not pictures) and tweet_media_ids:
                raise ValueError(f'No such media with id: {tweet_media_ids}')
            tweet.pictures.extend(pictures)
            s.commit()
            return tweet.id

    @staticmethod
    def add_like(id:int, api_key: str) -> bool:
        """Создание лайка на твит"""
        with session() as s:

            user = s.get(User, api_key)
            tweet = s.get(Tweet, id)
            if user and tweet:
                tweet.users_liked.add(user)
                s.commit()
                return True
            return False

    @staticmethod
    def delete_like(id:int, api_key: str) -> bool:
        """Удаление лайка на твит"""
        with session() as s:
            user = s.get(User, api_key)
            tweet = s.get(Tweet, id)
            if user and tweet:
                tweet.users_liked.discard(user)
                s.commit()
                return True
            return False