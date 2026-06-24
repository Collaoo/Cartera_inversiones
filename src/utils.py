import functools
import logging
import time

from config.settings import MAX_RETRIES, RETRY_BACKOFF

logger = logging.getLogger(__name__)


def retry(max_attempts=None, backoff=None, exceptions=(Exception,)):
    if max_attempts is None:
        max_attempts = MAX_RETRIES
    if backoff is None:
        backoff = RETRY_BACKOFF

    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            last_exc = None
            for attempt in range(1, max_attempts + 1):
                try:
                    return func(*args, **kwargs)
                except exceptions as e:
                    last_exc = e
                    logger.warning(
                        'Attempt %d/%d failed for %s: %s',
                        attempt, max_attempts, func.__name__, e,
                    )
                    if attempt < max_attempts:
                        delay = backoff ** attempt
                        logger.debug('Retrying in %.1fs...', delay)
                        time.sleep(delay)
            logger.error(
                'All %d attempts failed for %s', max_attempts, func.__name__
            )
            raise last_exc
        return wrapper
    return decorator
