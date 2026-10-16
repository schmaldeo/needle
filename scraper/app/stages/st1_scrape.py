# dynamically creates PageScraper objects based on pages field in the config, then returns data scraped by these scrapers

import importlib
import inspect
import psycopg
from contextlib import ExitStack
from playwright.sync_api import sync_playwright, PlaywrightContextManager

import app.common.db as db
from app.common.config import config
from app.common.logger import logger

from app.models.page_scraper import PageScraper
from app.models.listing import Listing
from app.models.queries import SELECT_COUNT

# dynamically creates a PageScraper object
def create_scraper(script_name: str, base_url: str, playwright_ctx: PlaywrightContextManager) -> PageScraper:
    module = importlib.import_module(f"pages.{script_name}")

    for _, obj in inspect.getmembers(module, inspect.isclass):
        if issubclass(obj, PageScraper) and obj is not PageScraper:
            return obj(base_url, playwright_ctst)

    raise ValueError(f"Class {script_name} doesn't inherit from PageScraper")


def scrape_listings(scraper: PageScraper) -> list[Listing]:
    logger.info(f"Scraping listings with {scraper.__class__.__name__}")
    data = scraper.get_listings()
    logger.info(f"{scraper.__class__.__name__} returned {len(data)} listings")
    return data

# adds a level of deduplication, purely for performance reasons - opening a page and reading it is expensive,
# whereas finding a single record in the DB is relatively cheap
def filter_existing_in_db(listings: list[Listing], cursor: psycopg.Cursor):
    for listing in listings[:]:
        logger.debug(f"Checking if {listing.url} exists in the database")

        query = SELECT_COUNT("listings", "url", listing.url)
        logger.debug(f"Executing {query}")

        cursor.execute(query)
        listing_exists = cursor.fetchone()[0]
        if listing_exists == 1:
            logger.info(f"Found listing {listing.url} that already exists in the DB. Not including in further processing.")
            listings.remove(listing)
        else:
            logger.debug(f"Listing {listing.url} doesn't exist in the database. Proceeding.")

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

    with ExitStack() as stack:
        conn = stack.enter_context(db.get_connection(config.db.connection))
        cursor = stack.enter_context(conn.cursor())
        playwright = stack.enter_context(sync_playwright())
        for script in scripts.values():
            logger.info(f"Running module {script.module}")
            
            scraper_instance = create_scraper(script.module, script.base_url, playwright)
            scraper = stack.enter_context(scraper_instance)

            data = scrape_listings(scraper)
            
            filter_existing_in_db(data, cursor)

            scrape_descriptions(scraper, data)
            
            merged_data.extend(data)
        
    logger.debug(f"All data from scrapers merged: {merged_data}")
    logger.info("Stage 1 ENDING")
    return merged_data
