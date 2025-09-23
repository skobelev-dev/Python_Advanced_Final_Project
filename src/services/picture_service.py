from sqlalchemy import select

from src.models import Picture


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
        await s.refresh(picture)
        return picture.id
