from sqlalchemy import Sequence, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.models.base import Base
from src import models


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(
        Sequence("i_d", start=1), unique=True, autoincrement=True
    )
    api_key: Mapped[str] = mapped_column(primary_key=True)
    username: Mapped[str] = mapped_column(String(40), nullable=False)
    shortname: Mapped[str] = mapped_column(String(40), nullable=False, unique=True)

    tweets: Mapped[list["models.tweet.Tweet"]] = relationship(
        back_populates="user", lazy="selectin"
    )

    tweets_liked: Mapped[list["models.tweet.Tweet"]] = relationship(
        back_populates="users_liked", secondary="likes_on_tweets", lazy="selectin"
    )

    followers: Mapped[set["User"]] = relationship(
        back_populates="follow",
        secondary="followers_table",
        primaryjoin="User.api_key == Followers.following_api_key",
        secondaryjoin="User.api_key == Followers.follower_api_key",
        collection_class=set,
        lazy="selectin",
    )
    follow: Mapped[set["User"]] = relationship(
        back_populates="followers",
        secondary="followers_table",
        primaryjoin="User.api_key == Followers.follower_api_key",
        secondaryjoin="User.api_key == Followers.following_api_key",
        collection_class=set,
        lazy="selectin",
    )
