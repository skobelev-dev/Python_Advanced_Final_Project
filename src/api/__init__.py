from fastapi import APIRouter

from src.api.tweets import tweet_router
from src.api.users import user_router
from src.api.medias import medias_router
from src.api.exceptions import exc_router

main_router = APIRouter()
main_router.include_router(tweet_router)
main_router.include_router(user_router)
main_router.include_router(medias_router)
main_router.include_router(exc_router)
