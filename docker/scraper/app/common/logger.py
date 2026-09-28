import logging
import sys

def get_logger(log_name):
    logger = logging.getLogger(log_name)
    
    formatter = logging.Formatter('[%(asctime)s] p%(process)s {%(filename)s:%(lineno)d} %(levelname)s - %(message)s', '%m-%d %H:%M:%S')
    fileHandler = logging.FileHandler(f"log/{log_name}")
    fileHandler.setFormatter(formatter)

    logger.addHandler(fileHandler)
        
    return logger

def add_console_handler(logger: logging.Logger):
    consoleHandler = logging.StreamHandler(sys.stdout)
    consoleHandler.setFormatter(formatter)
    logger.addHandler(consoleHandler)

def set_level(logger: logging.Logger, level: int):
    logger.setLevel(level)

logger = get_logger("scraper.log")
