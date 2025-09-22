from fastapi import APIRouter, HTTPException

from starlette import status

from src import services
from src.api.config import DEP, SDEP

from src.schemas import MeSchema, ResponseSchema

user_router = APIRouter()

@user_router.get("/api/users/me", tags=["Пользователи 🙆‍♂️"], summary="Информация о себе")
async def read_user_me(api_key: str = DEP, s = SDEP) -> MeSchema:
    res = await services.UserService.me(api_key, s = s)
    return MeSchema(**res)

@user_router.get("/api/users/{id}", tags=["Пользователи 🙆‍♂️"], summary="Информация о другом пользователе")
async def read_user_other(id: int, s = SDEP) -> MeSchema:
    res = await services.UserService.other(id, s = s)
    return MeSchema(**res)


@user_router.delete("/api/users/{id}/follow" ,
          summary="Отписаться от пользователя",
          tags=["Пользователи 🙆‍♂️"],
          status_code=200)
async def unfollow_on_user(id: int, api_key: str = DEP, s = SDEP) -> ResponseSchema:
    result = await services.UserService.unfollow(id, api_key, s = s)
    if result:
        return ResponseSchema(result=result)
    data = ResponseSchema(result=result).model_dump()
    data["msg"] = 'No such user in db'
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=data)


@user_router.post("/api/users/{id}/follow" ,
          summary="Подписаться на пользователя",
          tags=["Пользователи 🙆‍♂️"],
          status_code=201)
async def follow_on_user(id: int, api_key: str = DEP, s = SDEP) -> ResponseSchema:
    result = await services.UserService.follow_on(id, api_key, s = s)
    if result:
        return ResponseSchema(result=result)
    data = ResponseSchema(result=result).model_dump()
    data["msg"] = 'No such user in db'
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=data)