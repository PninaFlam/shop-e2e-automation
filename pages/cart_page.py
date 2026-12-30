from playwright.sync_api import Page, expect

from pages.base_page import BasePage
from pages.components.header import Header


class CartPage(BasePage):
    def __init__(self, page: Page, base_url: str) -> None:
        super().__init__(page)
        self._base_url = base_url
        self._header = Header(page)
        self._sub_total = page.locator(
            "xpath=//tr[td[normalize-space()='Sub-Total:']]//span[contains(@class,'product-price')]"
        )
        self._remove_boxes = page.locator("input[name='removefromcart']")
        self._update = page.get_by_role("button", name="Update shopping cart")
        self._empty_message = page.get_by_text("Your Shopping Cart is empty!")

    def load(self) -> None:
        self.open(self._base_url)
        self.click_and_navigate(self._header.cart)
        self._sub_total.or_(self._empty_message).first.wait_for()

    def sub_total_text(self) -> str | None:
        """Price of the items without shipping; None when the cart is empty."""
        return None if self._empty_message.count() else self._sub_total.inner_text()

    def lines_count(self) -> int:
        return self._remove_boxes.count()

    def empty(self) -> None:
        self.load()
        if self.lines_count():
            for box in self._remove_boxes.all():
                box.check()
            self.click_and_navigate(self._update)
        expect(self._empty_message).to_be_visible()
