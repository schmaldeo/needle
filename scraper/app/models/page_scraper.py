from abc import ABC, abstractmethod

from playwright.sync_api import sync_playwright, PlaywrightContextManager, Browser, BrowserContext

from app.models.listing import Listing

class PageScraper(ABC):
    _playwright_ctx: PlaywrightContextManager
    _browser: Browser
    _browser_ctx: BrowserContext

    @property
    @abstractmethod
    def base_url(self) -> str:
        ...

    def __init__ (self):
        self._playwright_ctx = sync_playwright().start()
        self._browser = self._playwright_ctx.chromium.launch(
            executable_path='/usr/bin/chromium-browser',
            args=[
                '--disable-gpu',
                '--disable-dev-shm-usage',
                '--no-sandbox',
                '--disable-setuid-sandbox',
                '--disable-extensions',
                '--blink-settings=imagesEnabled=false'
            ]
        )
        self._browser_ctx = self._browser.new_context()

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        self._browser_ctx.close()
        self._browser.close()
        self._playwright_ctx.stop()

    @abstractmethod
    def get_listings(self) -> list[Listing]:
        pass

    @abstractmethod
    def get_description(self, url: str) -> str:
        pass
