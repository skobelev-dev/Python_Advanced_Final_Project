import random
from pathlib import Path
from typing import Annotated, List

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    FilePath,
    ValidationError,
    field_validator,
)


def get_random_id():
    num = random.randint(1, 10)
    return num


my_id = Annotated[int, Field(examples=[set(random.randint(1, 3) for _ in range(1))])]


class ResponseSchema(BaseModel):
    result: bool

    model_config = ConfigDict(extra="forbid")


class TweetAddSchema(BaseModel):
    tweet_data: str = Field(max_length=300)
    tweet_media_ids: List[int] | None = Field(
        default=None, examples=[set(random.randint(1, 3) for _ in range(3))]
    )

    @field_validator("tweet_media_ids")
    def check_values(cls, t):
        if any(i < 1 for i in t):
            raise ValidationError("Все числа должны быть >= 1")
        return t


class TweetSchema(ResponseSchema):
    tweet_id: my_id


class MediaSchema(ResponseSchema):
    media_id: my_id


class UserWhoLikedTweet(BaseModel):
    user_id: my_id
    name: str


class Author(BaseModel):
    id: my_id
    name: str


class TweetMiddlewareSchema(BaseModel):
    id: my_id
    content: str
    attachments: List[FilePath]
    author: Author
    likes: list[UserWhoLikedTweet]


class TweetMiddlewareSchemaPathEdition(TweetMiddlewareSchema):
    attachments: List[Path]


class TweetsSchemaPathEdition(ResponseSchema):
    tweets: list[TweetMiddlewareSchemaPathEdition]


class TweetsSchema(ResponseSchema):
    tweets: list[TweetMiddlewareSchema]


class UserForMeSchema(Author):
    followers: List[Author]
    following: List[Author]


class MeSchema(ResponseSchema):
    user: UserForMeSchema
