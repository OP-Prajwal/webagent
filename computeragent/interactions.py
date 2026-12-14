
from extractor import DOMExtractor


class BrowserInteractions:

    def __init__(self, dom: DOMExtractor):
        self.dom = dom

    async def click_element(self, element_id: str):
        locator = await self.dom.get_element(element_id)

        if await locator.is_disabled():
            raise RuntimeError(f"{element_id} is disabled")

        await locator.click()

        return {
            "success": True,
            "action": "click",
            "element_id": element_id
        }

    async def fill_input(self, element_id: str, value: str):
        locator = await self.dom.get_element(element_id)

        if await locator.is_disabled():
            raise RuntimeError(f"{element_id} is disabled")

        await locator.fill(value)

        return {
            "success": True,
            "action": "fill",
            "element_id": element_id,
            "value": value
        }

    async def select_option(self, element_id: str, value: str):
        locator = await self.dom.get_element(element_id)

        await locator.select_option(value=value)

        return {
            "success": True,
            "action": "select",
            "element_id": element_id,
            "value": value
        }

    async def press_key(self, element_id: str, key: str):
        locator = await self.dom.get_element(element_id)

        await locator.press(key)

        return {
            "success": True,
            "action": "press",
            "element_id": element_id,
            "key": key
        }
