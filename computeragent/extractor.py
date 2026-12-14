
from typing import Any
from playwright.async_api import Page, Locator


class DOMExtractor:
    """
    Extracts useful DOM information and creates temporary IDs
    that an AI agent can use to target page elements.

    The website does not need to provide IDs or classes.
    """

    def __init__(self, page: Page):
        self.page = page
        self.element_registry: dict[str, dict[str, Any]] = {}
        self.snapshot_counter = 0
        self.active_snapshot_id: int | None = None

    async def get_dom_snapshot(self) -> dict[str, Any]:
        """
        Extract visible interactive and semantic elements
        from the current page.
        """

        self.snapshot_counter += 1
        snapshot_id = self.snapshot_counter

        # Invalidate all previous element references.
        self.element_registry.clear()
        self.active_snapshot_id = snapshot_id

        elements = await self.page.evaluate("""
        () => {
            // Remove IDs from the previous snapshot.
            document.querySelectorAll('[data-agent-id]')
                .forEach(el => el.removeAttribute('data-agent-id'));

            const selectors = [
                'button',
                'a[href]',
                'input',
                'textarea',
                'select',
                '[role="button"]',
                '[role="link"]',
                '[role="textbox"]',
                '[role="checkbox"]',
                '[role="radio"]',
                '[role="combobox"]',
                '[role="menuitem"]',
                '[role="tab"]',
                '[contenteditable="true"]'
            ];

            const candidates = [
                ...new Set(
                    selectors.flatMap(selector =>
                        Array.from(document.querySelectorAll(selector))
                    )
                )
            ];

            function isVisible(el) {
                const style = window.getComputedStyle(el);
                const rect = el.getBoundingClientRect();

                return (
                    style.display !== 'none' &&
                    style.visibility !== 'hidden' &&
                    Number(style.opacity) !== 0 &&
                    rect.width > 0 &&
                    rect.height > 0
                );
            }

            function getText(el) {
                return (
                    el.innerText ||
                    el.textContent ||
                    ''
                ).trim().replace(/\\s+/g, ' ').slice(0, 200);
            }

            function getAccessibleName(el) {
                // Prefer explicit accessibility attributes.
                const ariaLabel = el.getAttribute('aria-label');
                if (ariaLabel) return ariaLabel.trim();

                const labelledBy = el.getAttribute('aria-labelledby');
                if (labelledBy) {
                    const text = labelledBy
                        .split(/\\s+/)
                        .map(id => document.getElementById(id)?.innerText || '')
                        .join(' ')
                        .trim();

                    if (text) return text;
                }

                // Associated label.
                if (el.labels && el.labels.length > 0) {
                    const labelText = Array.from(el.labels)
                        .map(label => label.innerText.trim())
                        .join(' ');

                    if (labelText) return labelText;
                }

                // Image alternative text.
                if (el.getAttribute('alt')) {
                    return el.getAttribute('alt');
                }

                // Button/link text.
                const text = getText(el);
                if (text) return text;

                return (
                    el.getAttribute('placeholder') ||
                    el.getAttribute('title') ||
                    el.getAttribute('name') ||
                    ''
                ).trim();
            }

            function getRole(el) {
                if (el.getAttribute('role')) {
                    return el.getAttribute('role');
                }

                const tag = el.tagName.toLowerCase();

                if (tag === 'button') return 'button';
                if (tag === 'a') return 'link';
                if (tag === 'textarea') return 'textbox';
                if (tag === 'select') return 'combobox';

                if (tag === 'input') {
                    const type = (el.type || 'text').toLowerCase();

                    if (type === 'checkbox') return 'checkbox';
                    if (type === 'radio') return 'radio';
                    if (type === 'submit' || type === 'button') return 'button';
                    if (type === 'search') return 'searchbox';
                    if (type === 'hidden') return null;

                    return 'textbox';
                }

                if (el.isContentEditable) return 'textbox';

                return null;
            }

            const result = [];
            let counter = 0;

            for (const el of candidates) {
                if (!isVisible(el)) continue;

                const tag = el.tagName.toLowerCase();
                const role = getRole(el);

                if (!role) continue;

                const id = `e${++counter}`;
                el.setAttribute('data-agent-id', id);

                const rect = el.getBoundingClientRect();

                const item = {
                    element_id: id,
                    tag,
                    role,
                    name: getAccessibleName(el),
                    text: getText(el),
                    placeholder: el.getAttribute('placeholder'),
                    input_type: el.getAttribute('type'),
                    disabled: Boolean(el.disabled) ||
                        el.getAttribute('aria-disabled') === 'true',
                    required: Boolean(el.required),
                    checked: typeof el.checked === 'boolean'
                        ? el.checked
                        : null,
                    value: 'value' in el ? el.value : null,
                    href: tag === 'a' ? el.href : null,
                    title: el.getAttribute('title'),
                    bounding_box: {
                        x: Math.round(rect.x),
                        y: Math.round(rect.y),
                        width: Math.round(rect.width),
                        height: Math.round(rect.height)
                    }
                };

                if (tag === 'select') {
                    item.options = Array.from(el.options).map(option => ({
                        label: option.text.trim(),
                        value: option.value,
                        selected: option.selected,
                        disabled: option.disabled
                    }));
                }

                result.push(item);
            }

            return result;
        }
        """)

        # Keep a Python-side registry for resolving IDs.
        for element in elements:
            element_id = element["element_id"]

            self.element_registry[element_id] = {
                "snapshot_id": snapshot_id,
                "tag": element["tag"],
                "role": element["role"],
                "name": element["name"]
            }

        return {
            "snapshot_id": snapshot_id,
            "url": self.page.url,
            "title": await self.page.title(),
            "element_count": len(elements),
            "elements": elements
        }

    async def get_element(self, element_id: str) -> Locator:
        """
        Resolve an agent-generated ID to a Playwright locator.
        """

        if self.active_snapshot_id is None:
            raise RuntimeError("No active DOM snapshot. Extract DOM first.")

        if element_id not in self.element_registry:
            raise ValueError(
                f"Unknown or stale element ID: {element_id}. "
                "Take a fresh DOM snapshot."
            )

        descriptor = self.element_registry[element_id]

        if descriptor["snapshot_id"] != self.active_snapshot_id:
            raise ValueError("Element belongs to an old DOM snapshot.")

        locator = self.page.locator(
            f'[data-agent-id="{element_id}"]'
        )

        count = await locator.count()

        if count != 1:
            raise RuntimeError(
                f"Expected exactly one element for {element_id}, "
                f"but found {count}. Refresh the DOM snapshot."
            )

        if not await locator.is_visible():
            raise RuntimeError(f"Element {element_id} is no longer visible.")

        return locator

    async def get_element_details(self, element_id: str) -> dict:
        """
        Retrieve current details for a specific element.
        """

        locator = await self.get_element(element_id)

        return await locator.evaluate("""
        el => ({
            tag: el.tagName.toLowerCase(),
            text: (el.innerText || el.textContent || '').trim(),
            value: 'value' in el ? el.value : null,
            disabled: Boolean(el.disabled),
            visible: Boolean(
                el.offsetWidth || el.offsetHeight ||
                el.getClientRects().length
            )
        })
        """)

    async def invalidate_snapshot(self):
        """
        Invalidate all element IDs.
        Call this after navigation or other major page changes.
        """

        self.element_registry.clear()
        self.active_snapshot_id = None
