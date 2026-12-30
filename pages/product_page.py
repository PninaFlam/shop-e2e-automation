import random

from playwright.sync_api import Locator, Page, expect

from pages.base_page import BasePage


class ItemUnavailableError(Exception):
    """The item cannot be added to the cart."""


class ProductPage(BasePage):
    def __init__(self, page: Page) -> None:
        super().__init__(page)
        # The id tells the item's own button from those of the related products below it.
        # A grouped product has one button per model; the first model is used.
        self._add_to_cart = page.locator("xpath=//input[starts-with(@id,'add-to-cart-button-')]").first
        # Every variant (size, color, ...) is a <dd> with either a drop-down or radio buttons.
        # Check boxes are optional extras and are left alone.
        self._variants = page.locator(
            "xpath=//div[contains(@class,'attributes')]//dd[.//select or .//input[@type='radio']]"
        )
        self._notification = page.locator("#bar-notification")
        self._messages = self._notification.locator(".content")

    def select_random_variants(self, rng: random.Random) -> list[str]:
        """Pick one value of every variant and return the choices."""
        return [self._choose(variant, rng) for variant in self._variants.all()]

    def add_to_cart(self) -> None:
        if not self._add_to_cart.count():
            raise ItemUnavailableError("there is no 'Add to cart' button (out of stock)")
        self._add_to_cart.click()
        self._messages.first.wait_for()
        if "success" not in (self._notification.get_attribute("class") or "").split():
            raise ItemUnavailableError("; ".join(self._messages.all_inner_texts()))

    def _choose(self, variant: Locator, rng: random.Random) -> str:
        drop_down = variant.locator("select")
        if drop_down.count():
            options = drop_down.locator("option").all()
            index = rng.randrange(len(options))
            # By index: selecting by value also matches the text, and sizes look like values.
            drop_down.select_option(index=index)
            expect(drop_down).to_have_value(options[index].get_attribute("value"))
            return " ".join(options[index].inner_text().split())

        radio = rng.choice(variant.locator("input[type='radio']").all())
        label = variant.locator(f"label[for='{radio.get_attribute('id')}']")
        label.click()  # color squares hide the radio button itself
        expect(radio).to_be_checked()
        return self._label_text(label)

    @staticmethod
    def _label_text(label: Locator) -> str:
        color = label.locator("[title]")
        return color.get_attribute("title") if color.count() else " ".join(label.inner_text().split())
