import logging
import os

# ✅ Correct package import
from backend.config import settings

# Create logs folder if not exists
os.makedirs(settings.LOG_FOLDER, exist_ok=True)

log_file = os.path.join(settings.LOG_FOLDER, "app.log")

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    handlers=[
        logging.FileHandler(log_file),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger("AI-Meeting-App")


def log_info(message: str):
    logger.info(message)


def log_error(message: str):
    logger.error(message)