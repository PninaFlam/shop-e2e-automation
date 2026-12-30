from decimal import Decimal

from pages.cart_page import CartPage
from utils.price_parser import parse_price
from utils.reporter import Reporter


class CartVerifier:
    """Checks that the cart sub-total is within the budget."""

    def __init__(self, cart_page: CartPage, reporter: Reporter) -> None:
        self._cart = cart_page
        self._reporter = reporter

    def verify(self, budget_per_item: Decimal, items_count: int) -> None:
        self._cart.load()
        self._reporter.screenshot(self._cart.page, "cart")
        text = self._cart.sub_total_text()
        total = parse_price(text) if text else Decimal(0)
        limit = budget_per_item * items_count
        self._reporter.info(
            f"Cart sub-total: {total} ({self._cart.lines_count()} items in the cart); "
            f"threshold: {limit} ({budget_per_item} x {items_count})"
        )
        assert total <= limit, f"Cart sub-total {total} exceeds {limit}"
