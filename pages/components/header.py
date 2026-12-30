import re

from playwright.sync_api import Page


class Header:
    """The top bar, so that pages are reached the way a user reaches them."""

    def __init__(self, page: Page) -> None:
        self.log_in = page.get_by_role("link", name="Log in", exact=True)
        self.account = page.locator(".header-links a[href='/customer/info']")
        self.cart = page.locator("#topcartlink").get_by_role("link", name=re.compile("^Shopping cart"))
