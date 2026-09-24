# relies on the fact that before running stage 2 a timestamp is saved in a variable,
# and in stage 3 it is used as a cutoff in the SELECT query, so only new records are selected,
# which in turn is possible by the fact that:
# 1. there is a unique index on listings.url
# 2. insert query has an ON CONFLICT DO NOTHING clause

from datetime import datetime

from app.models.queries import SELECT_WITH_CUTOFF
from app.models.listing import Listing
from app.common.logger import logger
from app.common.config import config
import app.common.db as db

def run(cutoff: datetime) -> list[Listing]:
    logger.info("Stage 3: listing selection STARTING")
    
    listings: list[Listing] = []
    with db.get_connection(config.db.connection) as connection:
        with connection.cursor() as cursor:
            schema_config = config.db.schemas["listings"]
            query = SELECT_WITH_CUTOFF("listings", schema_config, "created")

            logger.debug(f"Running {query} with param {cutoff}")
            cursor.execute(query, [cutoff])

            for record in cursor:
                logger.debug(f"Got row {record}")
                listing = Listing(
                    title=record[schema_config.index("title")],
                    company=record[schema_config.index("company")],
                    url=record[schema_config.index("url")],
                    description=record[schema_config.index("description")],
                    created=None
                )

                logger.debug(f"Created {listing} Listing object")
                listings.append(listing)

    logger.info("Stage 3 ENDING")
    return listings
