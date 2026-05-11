import logging
import os
from config.settings import LOG_DIR, LOG_FILE, LOG_LEVEL

os.makedirs(LOG_DIR, exist_ok=True)

logger = logging.getLogger("RuhumAI")
logger.setLevel(getattr(logging, LOG_LEVEL.upper(), logging.INFO))
logger.propagate = False

if not logger.handlers:
    formatter = logging.Formatter(
        "%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    console_handler = logging.StreamHandler()
    console_handler.setLevel(getattr(logging, LOG_LEVEL.upper(), logging.INFO))
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)

    file_handler = logging.FileHandler(LOG_FILE, encoding="utf-8")
    file_handler.setLevel(getattr(logging, LOG_LEVEL.upper(), logging.INFO))
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)

def shutdown_logging():
    """Safely shutdown logging and flush all handlers."""
    for handler in logger.handlers:
        try:
            handler.flush()
            handler.close()
        except Exception:
            pass  # Ignore errors during shutdown
    logging.shutdown()
