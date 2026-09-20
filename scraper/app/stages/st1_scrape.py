import json
import importlib

from app.common.config import config
from app.common.logger import logger

from app.models.listing import Listing

# runs a single scraper named script_name from pages dir
def run_scraper(script_name: str) -> list[Listing]:
    logger.info(f"Running {script_name}")
    module = importlib.import_module(f"pages.{script_name}")

    data = module.run()
    logger.debug(f"{script_name} returned:\n{data}")

    return data


# runs all scrapers defined in the config and returns all data returned by them 
# under one list of Listings
def run_all_scrapers() -> list[Listing]:
    merged_data: list[Listing] = []

    scripts = config.pages
    logger.info(f"Running all scrapers from {scripts}")

    # TODO add parallelism, add threadnum in config
    # not running in parallel, it kills rpi's cpu
    for script in scripts:
        data = run_scraper(script)
        merged_data.extend(data)
    
    logger.debug(f"All data from scrapers merged: {merged_data}")
    return merged_data
    