from playwright.sync_api import Page

from pages.base_page import BasePage
from pages.components.header import Header


class LoginPage(BasePage):
    def __init__(self, page: Page, base_url: str) -> None:
        super().__init__(page)
        self._base_url = base_url
        self._header = Header(page)
        self._email = page.get_by_label("Email:", exact=True)
        self._password = page.get_by_label("Password:", exact=True)
        self._submit = page.get_by_role("button", name="Log in", exact=True)
        self._errors = page.locator(".validation-summary-errors")

    def load(self) -> None:
        self.open(self._base_url)
        self.click_and_navigate(self._header.log_in)

    def submit(self, email: str, password: str) -> None:
        self._email.fill(email)
        self._password.fill(password)
        self.click_and_navigate(self._submit)

    def signed_in_as(self) -> str | None:
        """Email shown in the top bar; None when nobody is signed in."""
        return self._header.account.inner_text().strip() if self._header.account.count() else None

    def error_text(self) -> str:
        return " ".join(self._errors.inner_text().split()) if self._errors.count() else ""
