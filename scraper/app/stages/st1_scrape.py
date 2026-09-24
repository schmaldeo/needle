# runs all scrapers defined in the config file (scraper.yaml) which have a file in
# `pages` directory that return a list of Listing objects

import json
import importlib
import inspect

from app.common.config import config
from app.common.logger import logger

from app.models.page_scraper import PageScraper
from app.models.listing import Listing

def scrape_listings(script_name: str) -> list[Listing]:
    logger.info(f"Running module {script_name}")
    module = importlib.import_module(f"pages.{script_name}")

    for _, obj in inspect.getmembers(module, inspect.isclass):
        if issubclass(obj, PageScraper) and obj is not PageScraper:
            
            with obj() as scraper:
                data = scraper.get_listings()
                logger.debug(f"{script_name} returned {len(data)} listings")
                return data

    raise ValueError(f"Brak klasy dziedziczącej po PageScraper w module {script_name}")

def scrape_listing_description(script_name: str, listing: Listing) -> str:
    pass

def scrape_descriptions(script_name: str, listings: list[Listing]):
    for listing in listings:
        desc = scrape_listing_description(listing)
        listing.description = desc


# runs all scrapers defined in the config and returns all data returned by them 
# under one list of Listings
def run() -> list[Listing]:
    logger.info("Stage 1: scraping STARTING")
    merged_data: list[Listing] = []

    scripts = config.pages
    logger.info(f"Running all scrapers from {scripts}")

    # TODO add parallelism, add threadnum in config
    # not running in parallel, it kills rpi's cpu
    for script in scripts:
        data = scrape_listings(script)
        scrape_descriptions(script, data)
        merged_data.extend(data)
    
    logger.debug(f"All data from scrapers merged: {merged_data}")
    logger.info("Stage 1 ENDING")
    return merged_data
    