from fastapi import Header, Depends, APIRouter

router = APIRouter()

from starlette.templating import Jinja2Templates

DEFAULT_API_KEY = "test"

def common_query_param(api_key: str = Header(alias="Api-key", example=DEFAULT_API_KEY, default=DEFAULT_API_KEY)
):
    return api_key

DEP = Depends(common_query_param)

templates = Jinja2Templates(directory='templates')

allowed_content_types = {"image/jpeg"}

