from decimal import Decimal

from playwright.sync_api import Page

from pages.base_page import BasePage
from pages.components.result_card import ResultCard


class SearchResultsPage(BasePage):
    def __init__(self, page: Page, base_url: str) -> None:
        super().__init__(page)
        self._base_url = base_url
        self._search_box = page.locator("#small-searchterms")
        self._search_button = page.locator(".search-box").get_by_role("button", name="Search")
        self._advanced = page.get_by_label("Advanced search")
        self._in_descriptions = page.get_by_label("Search In product descriptions")
        self._max_price = page.locator("#Pt")
        self._filter_button = page.locator(".search-input").get_by_role("button", name="Search")
        self._no_results = page.get_by_text("No products were found that matched your criteria")
        self._cards = page.locator("xpath=//div[contains(@class,'search-results')]//div[@data-productid]")
        self._next = page.locator(".pager").get_by_role("link", name="Next", exact=True)

    def search(self, query: str) -> None:
        self.open(self._base_url)
        self._search_box.fill(query)
        self.click_and_navigate(self._search_button)

    def apply_max_price(self, max_price: Decimal) -> bool:
        """Filter by price, also matching product descriptions; False when there is no filter."""
        if not self._advanced.count() or not self._max_price.count():
            return False
        self._advanced.check()  # reveals the price range
        self._in_descriptions.check()
        self._max_price.fill(str(max_price))
        self.click_and_navigate(self._filter_button)
        return True

    def has_no_results_message(self) -> bool:
        return self._no_results.count() > 0

    def cards(self) -> list[ResultCard]:
        return [ResultCard(card) for card in self._cards.all()]

    def go_to_next_page(self) -> bool:
        if not self._next.count():
            return False
        self.click_and_navigate(self._next)
        return True
