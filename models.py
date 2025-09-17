import datetime
from typing import List

from sqlalchemy import String, create_engine, ForeignKey, text
from sqlalchemy.orm import DeclarativeBase, sessionmaker, query, Mapped, mapped_column, relationship
from sqlalchemy.sql.annotation import Annotated
from sqlalchemy_utils import create_database, database_exists
from config import settings

class Base(DeclarativeBase):
    pass

if not database_exists(settings.database_url_psycopg):
    create_database(settings.database_url_psycopg)

engine = create_engine(settings.database_url_psycopg, echo=True)
Session = sessionmaker(engine)
session = Session()

int_pk = Annotated[int, mapped_column(primary_key=True)]

class User(Base):
    __tablename__ = "users"

    api_key: Mapped[str] = mapped_column(primary_key=True)
    username: Mapped[str] = mapped_column(String(40), nullable=False)
    shortname: Mapped[str] = mapped_column(String(40), nullable=False, unique=True)

    tweets: Mapped[list["Tweet"]] = relationship(back_populates="user")

    tweets_liked: Mapped[list["Tweet"]] = relationship(
        back_populates="users_liked",
        secondary="likes_on_tweets"
    )

    followers: Mapped[list["User"]] = relationship(
        back_populates="follow",
        secondary="followers_table",
        primaryjoin="User.api_key == Followers.following_api_key",
        secondaryjoin="User.api_key == Followers.follower_api_key"
    )
    follow: Mapped[list["User"]] = relationship(
        back_populates="followers",
        secondary="followers_table",
        primaryjoin="User.api_key == Followers.follower_api_key",
        secondaryjoin="User.api_key == Followers.following_api_key"
    )

class LikeOnTweet(Base):
    __tablename__ = 'likes_on_tweets'

    user_api_key: Mapped[str] = mapped_column(

        ForeignKey("users.api_key"),
        primary_key=True,
    )
    tweet_id: Mapped[int] = mapped_column(

        ForeignKey("tweets.id"),
        primary_key=True,
    )



class  Followers(Base):
    __tablename__ = "followers_table"

    follower_api_key: Mapped[str] = mapped_column(ForeignKey("users.api_key"), primary_key=True)
    following_api_key: Mapped[str] = mapped_column(ForeignKey("users.api_key"), primary_key=True)

class Tweet(Base):
    __tablename__ = "tweets"

    id: Mapped[int_pk] # type: ignore
    tweet_data: Mapped[str] = mapped_column(String(140))
    api_key: Mapped[str] = mapped_column(ForeignKey("users.api_key", ondelete="CASCADE"))
    created_at: Mapped[datetime.datetime] = mapped_column(server_default=text("TIMEZONE('utc', now())"))

    user: Mapped["User"] = relationship(back_populates="tweets")

    users_liked: Mapped[list["User"]] = relationship(
        back_populates="tweets_liked",
        secondary="likes_on_tweets"
    )

    pictures: Mapped[list["Picture"]] = relationship(
        back_populates="tweets",
        secondary="pictures_in_tweets",
    )

    def to_dict(self):
        return {"id": self.id, "text": self.tweet_data}




class Picture(Base):
    __tablename__ = "pictures"

    id: Mapped[int_pk] # type: ignore
    path: Mapped[str] = mapped_column(unique=True)

    tweets: Mapped[list["Tweet"]] = relationship(
        back_populates="pictures",
        secondary="pictures_in_tweets",
    )

class PicturesInTweets(Base):
    __tablename__ = "pictures_in_tweets"

    tweet_id: Mapped[int] = mapped_column(ForeignKey("tweets.id"), primary_key=True)
    picture_id: Mapped[int] = mapped_column(ForeignKey("pictures.id"), primary_key=True)

def init_users():
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    usernames = ("Никита Сиплый", "Алёна Мирная", "Бенедикт Банкомат", "Паша Вольный", "Владимир Богатырёв")
    shortnames = ("@onikita667", "@solneshko11038", "@id625034681", "@samurai_148853", "@dimidrol0505")
    api_keys = ("0c77a99586291d71d025b6bdcee9158a", "e418487529b2c07a1e67bf93af01b08d",
                "e12508243b7392b423c4c6f4cd3baecc", "c25b724ebe8d1ad71c2bd553d31a5760",
                "2d2bd7a434ababe9bd12bc0b145dbbba")
    users = map(lambda u_name, s_name, key: User(apy_key=key, usernames=u_name, shortname=s_name),
                usernames, shortnames, api_keys)

def create_tweet(api_key: str, tweet_data: str, tweet_media_ids: List[int] = None):
    new_tweet = Tweet(tweet_data=tweet_data, api_key=api_key, tweet_media_ids=tweet_media_ids)
    session.add(new_tweet)
    session.commit()
    tweet_id = new_tweet.to_dict().get('id')
    return tweet_id

def get_tweets(api_key: str):
    res = query.Query(Tweet).where(Tweet.api_key == api_key).all()
    return res

if __name__ == '__main__':
    init_users()


