from src.models import session, Picture
from sqlalchemy import select

class PictureService:
    @staticmethod
    def create_picture(path: str) -> int:
        """Создание нового твита"""
        with session() as s:
            exist = s.execute(select(Picture.id).where(Picture.path == path)).scalar_one_or_none()
            if exist:
                return exist
            picture = Picture(path=path)
            s.add(picture)
            s.commit()
            return picture.id