from dataclasses import astuple

from app.common.logger import logger
from app.common.config import config
from app.models.queries import INSERT_TEMPLATE
from app.models.listing import Listing

import app.common.db as db

def insert_listings(listings: list[Listing]):
    query = INSERT_TEMPLATE("listings", config.db.schemas["listings"])

    with db.get_connection(config.db.connection) as connection:
        with connection.cursor() as cursor:
            logger.debug(f"Running {query} with {listings}")
            cursor.executemany(query, [astuple(listing) for listing in listings])

            logger.debug("Comitting")
            connection.commit()
