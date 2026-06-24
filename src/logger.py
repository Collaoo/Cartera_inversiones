import logging
import sys

from config.settings import LOG_LEVEL, LOG_FILE

_logging_configured = False


def setup_logging():
    global _logging_configured
    if _logging_configured:
        return
    _logging_configured = True

    logger = logging.getLogger()
    level = getattr(logging, LOG_LEVEL.upper(), logging.INFO)
    logger.setLevel(level)

    file_fmt = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    console_fmt = logging.Formatter('%(levelname)s - %(message)s')

    fh = logging.FileHandler(LOG_FILE)
    fh.setLevel(level)
    fh.setFormatter(file_fmt)
    logger.addHandler(fh)

    ch = logging.StreamHandler(sys.stdout)
    ch.setLevel(level)
    ch.setFormatter(console_fmt)
    logger.addHandler(ch)
