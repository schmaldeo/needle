import logging

def get_logger(log_name):
    logger = logging.getLogger(log_name)
    logger.setLevel(logging.INFO)
    
    formatter = logging.Formatter('[%(asctime)s] p%(process)s {%(filename)s:%(lineno)d} %(levelname)s - %(message)s', '%m-%d %H:%M:%S')
    fileHandler = logging.FileHandler(log_name)
    fileHandler.setFormatter(formatter)
    
    if not logger.handlers:
        logger.addHandler(fileHandler)
        
    return logger

logger = get_logger("scraper.log")
