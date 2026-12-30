from playwright.sync_api import Locator, Page, Response


class BasePage:
    def __init__(self, page: Page) -> None:
        self.page = page

    def open(self, url: str) -> None:
        self._check(self.page.goto(url, wait_until="domcontentloaded"))

    def click_and_navigate(self, target: Locator) -> None:
        with self.page.expect_navigation(wait_until="domcontentloaded") as navigation:
            target.click()
        self._check(navigation.value)

    @staticmethod
    def _check(response: Response | None) -> None:
        if response is not None and not response.ok:
            raise RuntimeError(f"HTTP {response.status} at {response.url}")
