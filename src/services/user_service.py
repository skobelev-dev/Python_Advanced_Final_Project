from src.models import session, User
from sqlalchemy import select

class UserService:
    @staticmethod
    def follow(id: int, api_key: str) -> bool:
        """Подписка на пользователя"""
        with session() as s:
            new_follower = s.execute(select(User).filter_by(api_key=api_key)).scalar_one_or_none()
            following = s.execute(select(User).filter_by(id=id)).scalar_one_or_none()
            if new_follower and following:
                following.followers.add(new_follower)
                s.commit()
                return True
            return False

    @staticmethod
    def unfollow(id: int, api_key: str) -> bool:
        """Отписка от пользователя"""
        with session() as s:
            old_follower = s.get(User, api_key)
            following = s.execute(select(User).filter_by(id=id)).scalar_one_or_none()
            if old_follower and following:
                following.followers.discard(old_follower)
                s.commit()
                return True
            return False

    @staticmethod
    def show_tweets_for_user(api_key: str):
        """Формируем ленту из твитов для юзера, 3 твита с каждого друга"""
        with session() as s:

            our_user = s.execute(select(User).filter_by(api_key=api_key)).scalar_one_or_none()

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

            return data


    @staticmethod
    def me(api_key: str):
        """Информация о текущем пользователе"""
        with session() as s:

            me = s.get(User, api_key)
            print(f'{api_key=}')
            data = {
                "result": True,
                "user": {
                    "id": me.id,
                    "name": me.username,
                    "followers": [{"id": u.id, "name": u.username} for u in me.followers],
                    "following": [{"id": u.id, "name": u.username} for u in me.follow]
                }
            }

            print(data)

            return data


    @staticmethod
    def other(id: int) -> dict | None:
        """Информация о другом пользователе"""
        with session() as s:
            other = s.execute(select(User).filter_by(id=id)).scalar_one_or_none()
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