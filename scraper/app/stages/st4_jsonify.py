# returns a clean json of the output from stage 3 for further processing by n8n
# note that print is handled by the entrypoint file
# this module is only responsible for transforming the data from py objects to json

from dataclasses import asdict
import json

from app.common.logger import logger
from app.models.listing import Listing

def run(listings: list[Listing]) -> str:
    logger.info("Stage 4: jsonification STARTING")
    dict_listings = []
    for listing in listings:
        data = asdict(listing)
        data.pop('created', None)
        dict_listings.append(data)

    json_data = json.dumps(dict_listings, indent=2, ensure_ascii=False)
    logger.debug(f"Returning {json_data}")
    logger.info("Stage 4 ENDING")

    return json_data
