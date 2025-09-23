import datetime

from sqlalchemy import ForeignKey, String, text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src import models
from src.models.base import Base, int_pk


class Tweet(Base):
    __tablename__ = "tweets"

    id: Mapped[int_pk]  # type: ignore
    tweet_data: Mapped[str] = mapped_column(String(140))
    api_key: Mapped[str] = mapped_column(
        ForeignKey("users.api_key", ondelete="CASCADE")
    )
    created_at: Mapped[datetime.datetime] = mapped_column(
        server_default=text("TIMEZONE('utc', now())")
    )

    user: Mapped["models.user.User"] = relationship(back_populates="tweets")

    users_liked: Mapped[set["models.user.User"]] = relationship(
        back_populates="tweets_liked",
        secondary="likes_on_tweets",
        collection_class=set,
        lazy="selectin",
    )

    pictures: Mapped[list["models.picture.Picture"]] = relationship(
        back_populates="tweets", secondary="pictures_in_tweets", lazy="selectin"
    )
