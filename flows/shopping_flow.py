from decimal import Decimal

from flows.cart_filler import CartFiller
from flows.cart_verifier import CartVerifier
from flows.item_collector import ItemCollector
from pages.login_page import LoginPage
from utils.reporter import Reporter


class ShoppingFlow:
    """The four functions of the exercise, delegating to one component each."""

    def __init__(
        self, collector: ItemCollector, filler: CartFiller, verifier: CartVerifier, reporter: Reporter
    ) -> None:
        self._collector = collector
        self._filler = filler
        self._verifier = verifier
        self._reporter = reporter

    @staticmethod
    def login(login_page: LoginPage, email: str, password: str) -> None:
        login_page.load()
        login_page.submit(email, password)
        if login_page.signed_in_as() != email:
            raise AssertionError(f"Sign-in failed: {login_page.error_text() or 'the account is not shown'}")

    def search_items_by_name_under_price(self, query: str, max_price: Decimal, limit: int = 5) -> list[str]:
        with self._reporter.step(f"Search '{query}' up to {max_price}, limit {limit}"):
            return self._collector.collect(query, max_price, limit)

    def add_items_to_cart(self, urls: list[str]) -> None:
        with self._reporter.step(f"Add {len(urls)} items to the cart"):
            self._filler.fill(urls)

    def assert_cart_total_not_exceeds(self, budget_per_item: Decimal, items_count: int) -> None:
        with self._reporter.step("Verify the cart total"):
            self._verifier.verify(budget_per_item, items_count)
