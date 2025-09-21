from contextlib import asynccontextmanager

from fastapi.encoders import jsonable_encoder
from starlette.responses import JSONResponse, FileResponse
from src.api.config import templates, common_query_param
from fastapi import FastAPI, Request, Depends
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from src.models.engine import check_db
from src.api import main_router
from fastapi.middleware.cors import CORSMiddleware



@asynccontextmanager
async def lifespan(app: FastAPI):
    check_db()
    print("done")
    yield


app = FastAPI(dependencies=[Depends(common_query_param)], lifespan=lifespan)

app.include_router(main_router)

app.mount("/css", StaticFiles(directory="static/css"), name="css")
app.mount("/js", StaticFiles(directory="static/js"), name="js")
app.mount("/static", StaticFiles(directory="static"), name="static")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[],
    # allow_methods=["GET", "POST", "PUT", "DELETE"],
    # allow_headers=["*"],
)

@app.get("/favicon.ico", include_in_schema=False)
async def favicon():
    return FileResponse("static/favicon.ico")

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    return JSONResponse(
		status_code=500,
		content=jsonable_encoder(
            {
                "code": 500,
                "msg": "Internal Server Error",
                "result": False, "error_type": f"{type(exc)}",
                "“error_message”": str(exc)
            }
        )
	)



@app.get("/", response_class=HTMLResponse)
async def main_page(request: Request):
    context = {"request": request}

    return templates.TemplateResponse("index.html", context)

