import logging
import sys

formatter = logging.Formatter(
    '[%(asctime)s] p%(process)s {%(filename)s:%(lineno)d} %(levelname)s - %(message)s',
    '%Y-%m-%d %H:%M:%S'
)

def get_logger(log_name):
    logger = logging.getLogger(log_name)

    consoleHandler = logging.StreamHandler(sys.stdout)
    consoleHandler.setFormatter(formatter)
    logger.addHandler(consoleHandler)

    return logger

def set_level(logger: logging.Logger, level: int):
    logger.setLevel(level)

logger = get_logger("scraper.log")
