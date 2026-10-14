import app.common.logger as logger
from app.common.config import config, reload_config
from app.stages import st1_scrape, st2_insert, st3_select, st4_jsonify

def main():
    reload_config()

    if config.app.stdout_logging:
        logger.add_console_handler(logger.logger)

    logger.set_level(logger.logger, config.app.log_level)

    # TODO remove logging from config, log configuration here, common modules should not know about each other

    scraped_data = st1_scrape.run()
    st2_insert.run(scraped_data)
