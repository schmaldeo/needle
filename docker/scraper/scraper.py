from datetime import datetime, timezone

import app.common.logger as logger
from app.common.config import config, reload_config
from app.stages import st1_scrape, st2_insert, st3_select, st4_jsonify

def main():
    reload_config()

    if config.app.stdout_logging:
        logger.add_console_handler(logger.logger)

    logger.set_level(logger.logger, config.app.log_level)

    # TODO remove logging from config, log configuration here, common modules should not know about each other

    # stage 1 and 2 are logically coupled together, but decoupled from stage 3 and 4
    now = datetime.now(timezone.utc)
    scraped_data = st1_scrape.run()
    st2_insert.run(scraped_data)

    # same as above
    selected = st3_select.run(now)
    json = st4_jsonify.run(selected)
    return json
