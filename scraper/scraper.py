import app.common.logger as logger
from app.common.config import config, reload_config
from app.stages import st1_scrape, st2_insert

def main():
    reload_config()
    logger.set_level(logger.logger, config.app.log_level)

    scraped_data = st1_scrape.run()
    st2_insert.run(scraped_data)
