from app.common.logger import logger
from app.models.page_scraper import PageScraper
from app.models.listing import Listing

# class must inherit from PageScraper
class TemplateScraper(PageScraper):
    # PageScraper base class provides Browser and BrowserContext 
    # objects from playwright.sync_api in the form of:
    # - self._browser
    # - self._browser_ctx
    # reuse these for optimal performance

    def _set_up_browser(self):
        # any code related to setting the page up for scraping, like accepting cookies, etc.
        pass

    def get_listings(self) -> list[Listing]:
        # core logic responsible for getting the list of listings from scraped page.
        # do whatever you need to return a list of objects like below

        listing = Listing(
            # for each listing you NEED to provide these 3 fields
            title=None,
            company=None,
            # this URL is later used in get_description
            url=None
        )
        pass

    def get_description(self, url: str) -> str:
        # core logic responsible for getting a description for a listing from provided URL
        # returns a description string which is then inserted directly into the database

        # IMPORTANT: you can return raw HTML (it's even preferred). n8n is set up to transform that HTML into Markdown
        pass