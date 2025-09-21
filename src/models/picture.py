from sqlalchemy.orm import mapped_column, Mapped, relationship
from src.models.base import Base, int_pk
from src.models.tweet import Tweet

class Picture(Base):
    __tablename__ = "pictures"

    id: Mapped[int_pk] # type: ignore
    path: Mapped[str] = mapped_column(unique=True)

    tweets: Mapped[list["Tweet"]] = relationship(
        back_populates="pictures",
        secondary="pictures_in_tweets",
        lazy="selectin"
    )