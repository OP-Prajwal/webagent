
import asyncio
from verification import BrowserVerification
from manager import BrowserManager
from extractor import DOMExtractor
from interactions import BrowserInteractions


async def main():

    browser = BrowserManager()

    try:
        await browser.start()

        page = browser.get_page()
        verification = BrowserVerification(page)
        dom = DOMExtractor(page)
        interactions = BrowserInteractions(dom)

        # Step 1: Open a website.
        await page.goto("https://www.google.com")
        result = await verification.verify_navigation()

        print("\n========== VERIFICATION ==========")
        print(result)
        # Step 2: Extract the DOM.
        snapshot = await dom.get_dom_snapshot()

        print("\n========== DOM SNAPSHOT ==========")
        print(f"URL: {snapshot['url']}")
        print(f"Title: {snapshot['title']}")

        for element in snapshot["elements"]:
            print(
                f"\nID: {element['element_id']}"
                f"\nTag: {element['tag']}"
                f"\nRole: {element['role']}"
                f"\nName: {element['name']}"
                f"\nPlaceholder: {element['placeholder']}"
            )

        # Step 3: Find a search input.
        search_input = next(
    (
        element
        for element in snapshot["elements"]
        if element["tag"] in ("input", "textarea")
        and element["role"] in ("textbox", "searchbox", "combobox")
    ),
    None
)
        if not search_input:
            print("No search input found.")
            return

        # Step 4: Fill it using our generated ID.
        await interactions.fill_input(
            search_input["element_id"],
            "Playwright Python"
        )
        await interactions.press_key(
          search_input["element_id"],
           "Enter"
        )

        await page.wait_for_load_state("domcontentloaded")

        current_url = page.url
        page_title = await page.title()

        print("Current URL:", current_url)
        print("Page title:", page_title)

        if "/sorry/" in current_url:
            print("WARNING: Google blocked this automated request.")
            print("The browser interaction succeeded, but the search was blocked.")

        elif "/search" in current_url:
            print("Search navigation detected.")

        else:
            print("Unexpected navigation:", current_url)

        # Step 5: Refresh the DOM because the page may have changed.
        snapshot = await dom.get_dom_snapshot()

        print("\n========== UPDATED DOM ==========")

        for element in snapshot["elements"]:
            print(element)

    finally:
        await browser.close()


if __name__ == "__main__":
    asyncio.run(main())
