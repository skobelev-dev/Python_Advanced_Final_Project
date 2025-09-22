import os.path
from typing import Annotated
import pathlib
import aiofiles
from fastapi import HTTPException, UploadFile, File, APIRouter, Header
from starlette import status

from src import services
from src.api.config import allowed_content_types, SDEP

from src.schemas import MediaSchema

medias_router = APIRouter()

@medias_router.post('/api/medias', summary="Загрузить картинку", tags=["Изображения 🖼️"], status_code=201)
async def add_media(file: Annotated[UploadFile, File(description="only jpg allowed")], s = SDEP) -> MediaSchema:
    if not file.content_type in allowed_content_types:
        raise HTTPException(
            status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            detail=f"Allowed content types: {allowed_content_types}"
        )
    try:
        prefix = pathlib.Path(__file__).parent.parent
        path = os.path.join(prefix, 'static', 'pictures', file.filename)
        img_id = await services.PictureService.create_picture(path, s = s)
        async with aiofiles.open(path, 'wb') as new_file:
            data = await file.read()
            await new_file.write(data)


            response = MediaSchema(media_id=img_id, result=True)
            return response
    except OSError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"File recording error: {exc}"
        )
