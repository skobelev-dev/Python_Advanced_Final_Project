from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column

from src.models.base import Base


class PicturesInTweets(Base):
    __tablename__ = "pictures_in_tweets"

    tweet_id: Mapped[int] = mapped_column(ForeignKey("tweets.id"), primary_key=True)
    picture_id: Mapped[int] = mapped_column(ForeignKey("pictures.id"), primary_key=True)


class Followers(Base):
    __tablename__ = "followers_table"

    follower_api_key: Mapped[str] = mapped_column(
        ForeignKey("users.api_key"), primary_key=True
    )
    following_api_key: Mapped[str] = mapped_column(
        ForeignKey("users.api_key"), primary_key=True
    )


class LikeOnTweet(Base):
    __tablename__ = "likes_on_tweets"

    user_api_key: Mapped[str] = mapped_column(
        ForeignKey("users.api_key"),
        primary_key=True,
    )
    tweet_id: Mapped[int] = mapped_column(
        ForeignKey("tweets.id"),
        primary_key=True,
    )
