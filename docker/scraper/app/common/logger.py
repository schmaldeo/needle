import logging
import sys

formatter = logging.Formatter(
    '[%(asctime)s] p%(process)s {%(filename)s:%(lineno)d} %(levelname)s - %(message)s',
    '%m-%d %H:%M:%S'
)

def get_logger(log_name):
    logger = logging.getLogger(log_name)

    fileHandler = logging.FileHandler(f"log/{log_name}")
    fileHandler.setFormatter(formatter)

    if not any(isinstance(handler, logging.FileHandler) for handler in logger.handlers):
        logger.addHandler(fileHandler)

    return logger

def add_console_handler(logger: logging.Logger):
    if any(
        isinstance(handler, logging.StreamHandler)
        and not isinstance(handler, logging.FileHandler)
        for handler in logger.handlers
    ):
        return

    consoleHandler = logging.StreamHandler(sys.stdout)
    consoleHandler.setFormatter(formatter)
    logger.addHandler(consoleHandler)

def set_level(logger: logging.Logger, level: int):
    logger.setLevel(level)

logger = get_logger("scraper.log")
