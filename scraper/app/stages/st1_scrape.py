# dynamically creates PageScraper objects based on pages field in the config, then returns data scraped by these scrapers

import importlib
import inspect

from app.common.config import config
from app.common.logger import logger

from app.models.page_scraper import PageScraper
from app.models.listing import Listing

# dynamically creates a PageScraper object
def create_scraper(script_name: str, base_url: str) -> PageScraper:
    module = importlib.import_module(f"pages.{script_name}")

    for _, obj in inspect.getmembers(module, inspect.isclass):
        if issubclass(obj, PageScraper) and obj is not PageScraper:
            return obj(base_url)

    raise ValueError(f"Class {script_name} doesn't inherit from PageScraper")


def scrape_listings(scraper: PageScraper) -> list[Listing]:
    logger.info(f"Scraping listings with {scraper.__class__.__name__}")
    data = scraper.get_listings()
    logger.info(f"{scraper.__class__.__name__} returned {len(data)} listings")
    return data


def scrape_descriptions(scraper: PageScraper, listings: list[Listing]):
    logger.info(f"Scraping descriptions with {scraper.__class__.__name__}")
    i = 1
    for listing in listings:
        logger.info(f"Scraping description for {listing.title} at {listing.company} ({i}/{len(listings)})")
        try:
            desc = scraper.get_description(listing.url)
            listing.description = desc
        except Exception as e:
            logger.error(f"Error getting a description for {listing.url}:\n{e}")
            listing.description = "ERROR: Failed to get description"
        i += 1


def run() -> list[Listing]:
    logger.info("Stage 1: scraping STARTING")
    merged_data: list[Listing] = []

    scripts = config.pages
    logger.info(f"Running all scrapers from {scripts}")

    for script in scripts.values():
        logger.info(f"Running module {script.module}")
        
        scraper_instance = create_scraper(script.module, script.base_url)
        
        with scraper_instance as scraper:
            data = scrape_listings(scraper)
            scrape_descriptions(scraper, data)
            
            merged_data.extend(data)
    
    logger.debug(f"All data from scrapers merged: {merged_data}")
    logger.info("Stage 1 ENDING")
    return merged_data