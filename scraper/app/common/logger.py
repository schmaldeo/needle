import logging
import sys

def get_logger(log_name):
    logger = logging.getLogger(log_name)
    logger.setLevel(logging.DEBUG)
    
    formatter = logging.Formatter('[%(asctime)s] p%(process)s {%(filename)s:%(lineno)d} %(levelname)s - %(message)s', '%m-%d %H:%M:%S')
    fileHandler = logging.FileHandler(f"log/{log_name}")
    fileHandler.setFormatter(formatter)

    consoleHandler = logging.StreamHandler(sys.stdout)
    consoleHandler.setFormatter(formatter)
    
    logger.addHandler(fileHandler)
    logger.addHandler(consoleHandler)
        
    return logger

logger = get_logger("scraper.log")
