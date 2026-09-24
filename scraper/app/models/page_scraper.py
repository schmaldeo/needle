from abc import ABC, abstractmethod

from playwright.sync_api import sync_playwright, PlaywrightContextManager, Browser, BrowserContext, Page

from app.models.listing import Listing

class PageScraper(ABC):
    _playwright_ctx: PlaywrightContextManager
    _browser: Browser
    _browser_ctx: BrowserContext
    _page: Page

    @property
    @abstractmethod
    def base_url(self) -> str:
        ...

    # remove cookies popups, etc.
    @abstractmethod
    def _set_up_page(self):
        pass

    @abstractmethod
    def get_listings(self) -> list[Listing]:
        pass

    @abstractmethod
    def get_description(self, url: str) -> str:
        pass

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
        self._browser_ctx = self._browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            viewport={'width': 1920, 'height': 1080}
        )
        self._page = self._create_new_page()
        self._set_up_page()

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        self._page.close()
        self._browser_ctx.close()
        self._browser.close()
        self._playwright_ctx.stop()

    def _create_new_page(self) -> Page:
        self._browser_ctx.new_page()
        logger.debug("Created new page")

        page.route("**/*", lambda route: route.abort() if route.request.resource_type in ["image", "stylesheet", "font", "media"] else route.continue_())
