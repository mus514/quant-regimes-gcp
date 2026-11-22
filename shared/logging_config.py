"""Cloud Logging configuration for Cloud Functions Gen2.

Uses the official ``google-cloud-logging`` library to attach a Cloud
Logging handler to the Python root logger.  This ensures that all
standard ``logging`` calls (INFO and above) appear in the Cloud Console
with the correct severity, structured metadata, and trace context.

Reference:
    https://docs.cloud.google.com/logging/docs/setup/python

Usage — call once at module level in each Cloud Function ``main.py``::

    from shared.logging_config import setup_logging
    setup_logging()

After that, ``logging.getLogger(__name__)`` works normally and every
message at INFO+ is routed to Cloud Logging.
"""

import logging
import time
from functools import wraps
from typing import Any, Callable

import google.cloud.logging


def setup_logging(log_level: int = logging.INFO) -> None:
    """Attach the Cloud Logging handler to the Python root logger.

    This replaces any previous handler configuration so it is safe to
    call on every cold-start as well as on warm-start re-invocations.

    Args:
        log_level: Minimum severity to capture. Defaults to ``INFO``.
    """
    client = google.cloud.logging.Client()
    client.setup_logging(log_level=log_level)


def log_execution(func: Callable) -> Callable:
    """Decorator that logs function start, end, and duration.

    Designed for Cloud Function HTTP entry points.  Logs the function
    name, wall-clock execution time, and whether it succeeded or raised.
    """
    logger = logging.getLogger(func.__module__)

    @wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        func_name = func.__qualname__
        logger.info("START %s", func_name)
        start = time.time()
        try:
            result = func(*args, **kwargs)
            elapsed = time.time() - start
            logger.info("END %s — completed in %.1fs", func_name, elapsed)
            return result
        except Exception:
            elapsed = time.time() - start
            logger.exception("FAILED %s — after %.1fs", func_name, elapsed)
            raise

    return wrapper
