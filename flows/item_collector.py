from decimal import Decimal
from urllib.parse import urljoin

from pages.search_results_page import SearchResultsPage
from utils.price_parser import parse_price
from utils.reporter import Reporter


class ItemCollector:
    """Searches and picks up to `limit` item links that do not exceed the price."""

    def __init__(self, search_page: SearchResultsPage, reporter: Reporter, base_url: str) -> None:
        self._search = search_page
        self._reporter = reporter
        self._base_url = base_url

    def collect(self, query: str, max_price: Decimal, limit: int) -> list[str]:
        self._search.search(query)
        if not self._search.apply_max_price(max_price):
            self._reporter.warning("Max price filter is not available; filtering in code only")

        urls: list[str] = []
        pages_read = 1
        if self._search.has_no_results_message():
            self._reporter.info(f"The shop reports no matches for '{query}' up to {max_price}")
        else:
            self._collect_from_page(urls, max_price, limit)
            while len(urls) < limit and self._search.go_to_next_page():
                pages_read += 1
                self._collect_from_page(urls, max_price, limit)

        self._reporter.info(f"Found {len(urls)}/{limit} items up to {max_price} (pages read: {pages_read})")
        self._reporter.text("found items", "\n".join(urls) or "none")
        self._reporter.screenshot(self._search.page, "search results")
        return urls

    def _collect_from_page(self, urls: list[str], max_price: Decimal, limit: int) -> None:
        """Append matching links of the current page; fail if the page cannot be read."""
        cards = self._search.cards()
        if not cards:
            raise AssertionError("No result cards and no 'no products' message: unknown page or broken locator")

        readable = 0
        for card in cards:
            if len(urls) >= limit:
                return
            href = card.href()
            if href is None:
                continue
            try:
                price = parse_price(card.price_text())
            except ValueError as error:
                self._reporter.warning(f"Skipped item {href}: {error}")
                continue
            readable += 1
            url = urljoin(self._base_url, href)
            if price <= max_price and url not in urls:
                urls.append(url)
        if not readable:
            raise AssertionError(f"{len(cards)} cards found but no price and link could be read: broken locator")
