from playwright.sync_api import Locator


class ResultCard:
    def __init__(self, root: Locator) -> None:
        self._link = root.locator("xpath=.//h2/a[@href]")
        # A discounted item also shows its old price, in a separate span.
        self._price = root.locator("xpath=.//span[contains(@class,'actual-price')]")

    def href(self) -> str | None:
        return self._link.get_attribute("href") if self._link.count() else None

    def price_text(self) -> str:
        return self._price.inner_text() if self._price.count() else ""
