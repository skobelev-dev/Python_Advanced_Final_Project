from fastapi import APIRouter

exc_router = APIRouter()

@exc_router.get("/api/exc_test")
async def exc_test():
    raise Exception("meow")

