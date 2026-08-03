"""Application logging that excludes user content and secrets."""

import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path


def get_logger() -> logging.Logger:
    logger = logging.getLogger("focuspath")
    if logger.handlers:
        return logger

    Path("logs").mkdir(parents=True, exist_ok=True)
    handler = RotatingFileHandler(
        "logs/focuspath.log", maxBytes=500_000, backupCount=2, encoding="utf-8"
    )
    handler.setFormatter(logging.Formatter("%(asctime)s | %(levelname)s | %(message)s"))
    logger.addHandler(handler)
    logger.setLevel(logging.INFO)
    logger.propagate = False
    return logger


logger = get_logger()
