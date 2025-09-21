from src.models import session, engine
from sqlalchemy_utils import create_database, database_exists
from src.config import settings
from src.models.base import Base
from src.models.user import User
import asyncio


async def init_users():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
        await conn.run_sync(Base.metadata.create_all)

    usernames = ("Никита Сиплый", "Алёна Мирная", "Бенедикт Банкомат", "Паша Вольный", "Владимир Богатырёв")
    shortnames = ("@onikita667", "@solneshko11038", "@id625034681", "@samurai_148853", "@dimidrol0505")
    api_keys = ("test", "e418487529b2c07a1e67bf93af01b08d",
                "e12508243b7392b423c4c6f4cd3baecc", "c25b724ebe8d1ad71c2bd553d31a5760",
                "2d2bd7a434ababe9bd12bc0b145dbbba")

    async with session() as s:
        s.add_all(map(lambda u_name, s_name, key: User(api_key=key, username=u_name, shortname=s_name),
                    usernames, shortnames, api_keys))
        await s.commit()
if __name__ == '__main__':
    asyncio.run(init_users())