from loguru import logger as _logger
from app.core.config import settings


def setup_logging():
    _logger.remove()
    _logger.add(lambda msg: print(msg, end=""), level=settings.log_level)


logger = _logger
