from src.models import Picture
from sqlalchemy import select

class PictureService:
    @staticmethod
    async def create_picture(path: str, s) -> int:
        """Создание нового твита"""
        res = await s.execute(select(Picture.id).where(Picture.path == path))
        exist = res.scalar_one_or_none()
        if exist:
            return exist
        picture = Picture(path=path)
        s.add(picture)
        await s.commit()
        await s.refresh(picture.id)
        return picture.id