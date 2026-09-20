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
            columns = config.db.schemas["listings"]
            data_to_insert = [
                tuple(getattr(listing, col) for col in columns) 
                for listing in listings
            ]
            cursor.executemany(query, data_to_insert)

            logger.debug("Comitting")
            connection.commit()
