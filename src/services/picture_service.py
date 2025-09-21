from src.models import session, Picture
from sqlalchemy import select

class PictureService:
    @staticmethod
    async def create_picture(path: str) -> int:
        """Создание нового твита"""
        async with session() as s:
            res = await s.execute(select(Picture.id).where(Picture.path == path))
            exist = res.scalar_one_or_none()
            if exist:
                return exist
            picture = Picture(path=path)
            s.add(picture)
            await s.commit()
            await s.refresh(picture.id)
            return picture.id