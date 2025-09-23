import os.path
from contextlib import asynccontextmanager
import pathlib
from fastapi.encoders import jsonable_encoder
from fastapi import status
from starlette.responses import JSONResponse, FileResponse
from src.api.config import (
    templates,
    common_query_param,
    get_session,
    get_session_for_testing,
)
from fastapi import FastAPI, Request, Depends
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from src.api import main_router
from fastapi.middleware.cors import CORSMiddleware
from src.logging_loguru import logger


s_dept = get_session_for_testing
app = FastAPI(dependencies=[Depends(common_query_param), Depends(get_session)])


app.include_router(main_router)
path = pathlib.Path(__file__).parent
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
async def global_exception_handler(request: Request, exc: ValueError):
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
