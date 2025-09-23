from pathlib import Path

from loguru import logger

path = Path(__file__).parent
logger.add(
    path / "file.log",
    format="{time} | {level} | msg={message}",
    rotation="1 week",
    retention="1 month",
    compression="zip",
)
