from playwright.async_api import (
    async_playwright,Browser,BrowserContext,Page
)

class BrowserManager:
    def __init__(self,headless:bool=False):
        self.headless=headless
        self.playwright = None
        self.browser: Browser | None = None
        self.context: BrowserContext | None = None
        self.page: Page | None = None

    async def start(self):
         """Launch Chromium and create a browser session."""
         self.playwright = await async_playwright().start()
         self.browser = await self.playwright.chromium.launch(
            headless=self.headless
        )
         self.context = await self.browser.new_context(
            viewport={
                "width": 1366,
                "height": 768
            }
        )
         self.page = await self.context.new_page()
         print("Browser started successfully!")

         return self.page

    async def close(self):
        """close browser resources automatically"""
        if self.context:
            await self.context.close()

        if self.browser:
            await self.browser.close()

        if self.playwright:
            await self.playwright.stop()

        self.page = None
        self.context = None
        self.browser = None
        self.playwright = None

        print("Browser closed.")

    def get_page(self) -> Page:
        """Return the active browser page."""

        if not self.page:
            raise RuntimeError(
                "Browser is not running. Call start() first."
            )

        return self.page   

    async def new_tab(self, url: str | None = None) -> Page:
        """Create a new tab."""

        if not self.context:
            raise RuntimeError("Browser context is not initialized.")

        page = await self.context.new_page()

        if url:
            await page.goto(url, wait_until="domcontentloaded")

        self.page = page

        return page

    def get_all_tabs(self):
        """Return all currently open tabs."""

        if not self.context:
            return []

        return self.context.pages




