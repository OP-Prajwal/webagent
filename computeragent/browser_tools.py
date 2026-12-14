
from langchain.tools import tool

from navigation import BrowserNavigation
from extractor import DOMExtractor
from interactions import BrowserInteractions
from verification import BrowserVerification


def create_browser_tools(
    navigation: BrowserNavigation,
    dom: DOMExtractor,
    interactions: BrowserInteractions,
    verification: BrowserVerification
):
    """
    Register browser automation functions as LangChain tools.

    These tools are bound to the LLM and allow it to interact
    with the persistent Playwright browser instance.
    """

    # -----------------------------------------
    # 1. NAVIGATION
    # -----------------------------------------

    @tool
    async def open_url(url: str) -> dict:
        """Navigate the browser to the given HTTP or HTTPS URL."""
        return await navigation.open_url(url)

    # -----------------------------------------
    # 2. DOM EXTRACTION
    # -----------------------------------------

    @tool
    async def get_dom_snapshot() -> dict:
        """
        Inspect the current webpage and return its visible
        interactive elements.

        Always call this before interacting with page elements.
        """
        return await dom.get_dom_snapshot()

    # -----------------------------------------
    # 3. ELEMENT INTERACTIONS
    # -----------------------------------------

    @tool
    async def click_element(element_id: str) -> dict:
        """
        Click an element using its ID from the latest DOM snapshot.
        """
        return await interactions.click_element(element_id)

    @tool
    async def fill_input(element_id: str, value: str) -> dict:
        """
        Fill an input or textarea using its ID from the latest
        DOM snapshot.
        """
        return await interactions.fill_input(element_id, value)

    @tool
    async def press_key(element_id: str, key: str) -> dict:
        """
        Press a keyboard key on an element from the latest
        DOM snapshot.
        """
        return await interactions.press_key(element_id, key)

    # -----------------------------------------
    # 4. VERIFICATION
    # -----------------------------------------

    @tool
    async def verify_navigation() -> dict:
        """
        Verify the current browser navigation and detect
        common access-denied or challenge pages.
        """
        return await verification.verify_navigation()

    @tool
    async def verify_text(expected_text: str) -> dict:
        """
        Check whether the expected text is visible on the
        current webpage.
        """
        return await verification.verify_text(expected_text)

    # -----------------------------------------
    # 5. RETURN REGISTERED TOOLS
    # -----------------------------------------

    return [
        open_url,
        get_dom_snapshot,
        click_element,
        fill_input,
        press_key,
        verify_navigation,
        verify_text
    ]
