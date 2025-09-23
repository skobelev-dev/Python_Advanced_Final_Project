from loguru import logger
from pathlib import Path

path = Path(__file__).parent
logger.add(
    path / "file.log",
    format="{time} | {level} | msg={message}",
    rotation="1 week",
    retention="1 month",
    compression="zip",
)
