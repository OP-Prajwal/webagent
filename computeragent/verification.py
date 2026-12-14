
from playwright.async_api import Page
from urllib.parse import urlparse


class BrowserVerification:

    def __init__(self, page: Page):
        self.page = page

    async def verify_navigation(self, expected_url: str | None = None):
        """
        Verify the outcome of a navigation operation.
        """

        current_url = self.page.url
        page_title = await self.page.title()

        # Detect common blocking and challenge pages.
        if self._is_blocked(current_url, page_title):
            return {
                "success": False,
                "status": "blocked",
                "message": "Website blocked or challenged the automated request.",
                "current_url": current_url,
                "page_title": page_title
            }

        # Verify the expected URL if supplied.
        if expected_url:
            expected = urlparse(expected_url)
            current = urlparse(current_url)

            if (
                expected.netloc != current.netloc
                or expected.path != current.path
            ):
                return {
                    "success": False,
                    "status": "unexpected_navigation",
                    "message": "Navigation completed, but the expected URL was not reached.",
                    "expected_url": expected_url,
                    "current_url": current_url
                }

        return {
            "success": True,
            "status": "navigation_success",
            "message": "Navigation completed successfully.",
            "current_url": current_url,
            "page_title": page_title
        }

    def _is_blocked(self, url: str, title: str) -> bool:
        """
        Detect common anti-automation and access-denied pages.
        """

        blocked_url_patterns = [
            "/sorry/",
            "/captcha/",
            "/challenge/"
        ]

        blocked_title_patterns = [
            "access denied",
            "verify you are human",
            "unusual traffic",
            "security check"
        ]

        url_lower = url.lower()
        title_lower = title.lower()

        if any(pattern in url_lower for pattern in blocked_url_patterns):
            return True

        if any(pattern in title_lower for pattern in blocked_title_patterns):
            return True

        return False

    async def verify_text(self, expected_text: str):
        """
        Check whether expected text is visible on the page.
        """

        locator = self.page.get_by_text(
            expected_text,
            exact=False
        )

        exists = await locator.count() > 0

        if not exists:
            return {
                "success": False,
                "status": "text_not_found",
                "expected_text": expected_text
            }

        visible = await locator.first.is_visible()

        return {
            "success": visible,
            "status": "text_found" if visible else "text_not_visible",
            "expected_text": expected_text
        }

    async def verify_url(self, expected_url: str):
        """
        Check whether the current URL matches the expected URL.
        """

        current_url = self.page.url

        success = current_url == expected_url

        return {
            "success": success,
            "status": "url_matched" if success else "url_mismatch",
            "expected_url": expected_url,
            "current_url": current_url
        }
