from typing import Annotated

from sqlalchemy.orm import DeclarativeBase, mapped_column

from sqlalchemy.ext.asyncio import AsyncAttrs


int_pk = Annotated[int, mapped_column(primary_key=True)]


class Base(AsyncAttrs, DeclarativeBase):

    repr_cols_num = 3
    repr_cols_tuple = ()

    def __repr__(self):
        """Relationships не используются в repr так как могут вести к неожиданным подгрузкам"""
        cols = []
        t = self.repr_cols_num
        for inx, col in enumerate(self.__table__.columns.keys()):
            if col in self.repr_cols_tuple or t > 0:
                cols.append(f"{col}={getattr(self, col)}")
            else:
                t -= 1

        return f"<{self.__class__.__name__}> {", ".join(cols)}"
