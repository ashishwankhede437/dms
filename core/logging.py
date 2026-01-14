import logging
import os
from logging.handlers import TimedRotatingFileHandler

from db.events import current_user_id
from middleware.correlation import correlation_id_ctx


LOG_DIR = "logs"
os.makedirs(LOG_DIR, exist_ok=True)

LOG_FILE = os.path.join(LOG_DIR, "app.log")

logger = logging.getLogger("app_logger")
logger.setLevel(logging.INFO)


class ContextFilter(logging.Filter):
    def filter(self, record: logging.LogRecord) -> bool:
        record.correlation_id = correlation_id_ctx.get() or "-"
        record.user_id = current_user_id.get() or "-"
        return True


context_filter = ContextFilter()

handler = TimedRotatingFileHandler(
    LOG_FILE,
    when="midnight",
    interval=1,
    backupCount=7,
    encoding="utf-8",
    utc=True,
)

formatter = logging.Formatter(
    "%(asctime)s | %(levelname)s | %(name)s | "
    "req_id=%(correlation_id)s | user_id=%(user_id)s | "
    "%(message)s"
)

handler.setFormatter(formatter)
handler.addFilter(context_filter)
logger.addHandler(handler)


console = logging.StreamHandler()
console.setFormatter(formatter)
console.addFilter(context_filter)
logger.addHandler(console)
