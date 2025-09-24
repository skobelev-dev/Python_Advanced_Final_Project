import os.path
import pathlib
from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, Request, status
from fastapi.encoders import jsonable_encoder
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from starlette.responses import FileResponse, JSONResponse

from src.api import main_router
from src.api.config import (
    common_query_param,
    get_session,
    get_session_for_testing,
    templates,
)
from src.logging_loguru import logger
from src.services.db_init import init_users


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Приложение только что запустилось")
    await init_users()
    yield


s_dept = get_session_for_testing
app = FastAPI(
    dependencies=[Depends(common_query_param), Depends(get_session)], lifespan=lifespan
)


app.include_router(main_router)
path = pathlib.Path(__file__).parent
logger.info(f"Путь до статики - {path}")
app.mount(
    "/css", StaticFiles(directory=os.path.join(path, "static", "css")), name="css"
)
app.mount("/js", StaticFiles(directory=os.path.join(path, "static", "js")), name="js")
app.mount("/static", StaticFiles(directory=os.path.join(path, "static")), name="static")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[],
    # allow_methods=["GET", "POST", "PUT", "DELETE"],
    # allow_headers=["*"],
)


@app.get("/favicon.ico", include_in_schema=False)
async def favicon():
    return FileResponse("static/favicon.ico")


@app.exception_handler(ValueError)
async def global_value_error_handler(request: Request, exc: ValueError):
    logger.error(f"HTTP error occurred: {404} - {type(exc)} - {str(exc)}")
    return JSONResponse(
        status_code=status.HTTP_404_NOT_FOUND,
        content=jsonable_encoder(
            {
                "code": 404,
                "msg": "Not found",
                "result": False,
                "error_type": f"{type(exc)}",
                "error_message": str(exc),
            }
        ),
    )


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error(f"HTTP error occurred: {500} - {type(exc)} - {str(exc)}")
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "code": 500,
            "msg": "Internal Server Error",
            "result": False,
            "error_type": str(type(exc)),
            "error_message": str(exc),
        },
    )


@app.get("/", response_class=HTMLResponse)
async def main_page(request: Request):
    context = {"request": request}

    return templates.TemplateResponse("index.html", context)
