# attempts to insert all listings found by scraper in stage 1
# to the database
# database engine handles duplicate insertion by using an unique index
# on `url` column together with an ON CONFLICT DO NOTHING clause
# however, duplicates shouldn't exist as they are filtered out in the
# first stage for performance reasons

from dataclasses import astuple

from app.common.logger import logger
from app.common.config import config
from app.models.queries import INSERT_TEMPLATE
from app.models.listing import Listing

import app.common.db as db

def run(listings: list[Listing]):
    logger.info("Stage 2: listing insertion STARTING")

    with db.get_connection(config.db.connection) as connection:
        with connection.cursor() as cursor:
            query = INSERT_TEMPLATE("listings", config.db.schemas["listings"])

            logger.debug(f"Running {query} with {listings}")
            columns = config.db.schemas["listings"]
            data_to_insert = [
                tuple(getattr(listing, col) for col in columns) 
                for listing in listings
            ]
            cursor.executemany(query, data_to_insert)

            logger.debug("Comitting")
            connection.commit()
    logger.info("Stage 2 ENDING")
