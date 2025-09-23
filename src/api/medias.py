import os.path
import pathlib
from typing import Annotated

import aiofiles
from fastapi import APIRouter, File, HTTPException, UploadFile
from starlette import status

from src import services
from src.api.config import SDEP, allowed_content_types
from src.logging_loguru import logger
from src.schemas import MediaSchema

medias_router = APIRouter()


@medias_router.post(
    "/api/medias", summary="Загрузить картинку", tags=["Изображения 🖼️"], status_code=201
)
async def add_media(
    file: Annotated[UploadFile, File(description="only jpg allowed")], s=SDEP
) -> MediaSchema:
    logger.info(f"Пользователь загружает картинку(-ки)")
    if not file.content_type in allowed_content_types:
        logger.exception(file.content_type)
        raise HTTPException(
            status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            detail=f"Allowed content types: {allowed_content_types}",
        )
    try:
        prefix = pathlib.Path(__file__).parent.parent
        path = os.path.join(
            prefix, "static", "pictures", file.filename if file.filename else " "
        )
        img_id = await services.PictureService.create_picture(path, s=s)
        logger.debug(img_id)
        async with aiofiles.open(path, "wb") as new_file:
            data = await file.read()
            await new_file.write(data)

            response = MediaSchema(media_id=img_id, result=True)
            logger.debug(response)
            return response
    except OSError as exc:
        logger.exception(exc)
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"File recording error: {exc}",
        )
