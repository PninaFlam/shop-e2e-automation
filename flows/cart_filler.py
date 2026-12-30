import random
from collections.abc import Callable

from playwright.sync_api import Page

from models.item_result import ItemResult
from pages.product_page import ProductPage
from utils.reporter import Reporter


class CartFiller:
    """Adds each item in its own tab, choosing variants at random."""

    def __init__(
        self,
        new_tab: Callable[[], Page],
        reporter: Reporter,
        seed: int | None = None,
        product_page: Callable[[Page], ProductPage] = ProductPage,
    ) -> None:
        self._new_tab = new_tab
        self._reporter = reporter
        self._product_page = product_page
        self._seed = random.randrange(10**6) if seed is None else seed
        self._rng = random.Random(self._seed)

    def fill(self, urls: list[str]) -> None:
        self._reporter.info(f"Random variant seed: {self._seed}")
        results: list[ItemResult] = []
        try:
            for number, url in enumerate(urls, start=1):
                results.append(self._add(number, url))
        finally:
            self._reporter.text("items summary", self._summary(urls, results))
        added = sum(result.added for result in results)
        if urls and not added:
            raise AssertionError("None of the found items could be added to the cart")
        if added < len(urls):
            self._reporter.warning(f"Only {added} of {len(urls)} items were added")

    def _add(self, number: int, url: str) -> ItemResult:
        with self._reporter.step(f"Item {number}: {url}"):
            tab = self._new_tab()
            try:
                product = self._product_page(tab)
                product.open(url)
                variants = tuple(product.select_random_variants(self._rng))
                product.add_to_cart()
                self._reporter.info(f"Added to cart: {url} {', '.join(variants)}".rstrip())
                self._reporter.screenshot(tab, f"item {number} added")
                return ItemResult(url, added=True, variants=variants)
            except Exception as error:  # one bad item must not stop the others
                reason = (str(error).splitlines() or [type(error).__name__])[0]
                self._reporter.warning(f"Item {number} was not added: {reason}")
                self._reporter.screenshot(tab, f"item {number} failed")
                return ItemResult(url, added=False, error=reason)
            finally:
                tab.close()

    @staticmethod
    def _summary(urls: list[str], results: list[ItemResult]) -> str:
        lines = [
            f"{number}. {'ADDED ' if r.added else 'FAILED'} {r.url} {', '.join(r.variants)} {r.error}".rstrip()
            for number, r in enumerate(results, start=1)
        ]
        lines += [f"{n}. NOT TRIED {url}" for n, url in enumerate(urls[len(results):], start=len(results) + 1)]
        return "\n".join(lines) or "no items"
