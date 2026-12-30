import logging
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path

import allure
from playwright.sync_api import Error, Page

logger = logging.getLogger("shop_e2e")


class Reporter:
    """The only place that knows about Allure."""

    @contextmanager
    def step(self, title: str) -> Iterator[None]:
        logger.info(title)
        with allure.step(title):
            yield

    def info(self, message: str) -> None:
        logger.info(message)
        with allure.step(message):
            pass

    def warning(self, message: str) -> None:
        logger.warning(message)
        with allure.step(f"WARNING: {message}"):
            pass

    def text(self, name: str, content: str) -> None:
        allure.attach(content, name=name, attachment_type=allure.attachment_type.TEXT)

    def screenshot(self, page: Page, name: str) -> None:
        try:
            image = page.screenshot(animations="disabled")
        except Error as error:  # a slow page must not turn a passed step into a failure
            self.warning(f"No screenshot '{name}': {str(error).splitlines()[0]}")
            return
        allure.attach(image, name=name, attachment_type=allure.attachment_type.PNG)

    def trace(self, path: Path) -> None:
        allure.attach.file(str(path), name="Playwright trace", extension="zip")
