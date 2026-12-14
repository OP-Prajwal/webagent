
from manager import BrowserManager


class BrowserNavigation:

    def __init__(self, manager: BrowserManager):
        self.manager = manager

    async def open_url(self, url: str):
        page = self.manager.get_page()

        response = await page.goto(
            url,
            wait_until="domcontentloaded",
            timeout=30000
        )

        return {
            "success": response is not None,
            "url": page.url,
            "title": await page.title(),
            "status_code": response.status if response else None
        }

    async def go_back(self):
        page = self.manager.get_page()

        response = await page.go_back(
            wait_until="domcontentloaded"
        )

        return {
            "success": response is not None,
            "url": page.url
        }

    async def go_forward(self):
        page = self.manager.get_page()

        response = await page.go_forward(
            wait_until="domcontentloaded"
        )

        return {
            "success": response is not None,
            "url": page.url
        }

    async def reload_page(self):
        page = self.manager.get_page()

        await page.reload(
            wait_until="domcontentloaded"
        )

        return {
            "success": True,
            "url": page.url
        }

    async def get_current_url(self):
        page = self.manager.get_page()

        return page.url

    async def get_page_title(self):
        page = self.manager.get_page()

        return await page.title()
