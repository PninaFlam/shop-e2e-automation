from collections.abc import Iterator

import pytest
from playwright.sync_api import Browser, BrowserContext

from config.settings import Settings, load_settings
from flows.cart_filler import CartFiller
from flows.cart_verifier import CartVerifier
from flows.item_collector import ItemCollector
from flows.shopping_flow import ShoppingFlow
from pages.cart_page import CartPage
from pages.login_page import LoginPage
from pages.search_results_page import SearchResultsPage
from utils.reporter import Reporter


@pytest.hookimpl(wrapper=True)
def pytest_runtest_makereport(item, call):
    report = yield
    if report.when == "call":
        item.call_failed = report.failed
    return report


@pytest.fixture(scope="session")
def settings() -> Settings:
    return load_settings()


@pytest.fixture(scope="session")
def browser_type_launch_args(browser_type_launch_args: dict, settings: Settings) -> dict:
    return {**browser_type_launch_args, "headless": settings.headless}


@pytest.fixture(scope="session")
def signed_in_context(browser: Browser, settings: Settings) -> Iterator[BrowserContext]:
    """One sign-in per run. Tracing starts later, so the password is never recorded."""
    context = browser.new_context(locale=settings.locale)
    context.set_default_timeout(settings.action_timeout_ms)
    context.set_default_navigation_timeout(settings.navigation_timeout_ms)
    page = context.new_page()
    try:
        ShoppingFlow.login(LoginPage(page, settings.base_url), settings.email, settings.password)
        Reporter().screenshot(page, "signed in")
    except Exception:
        Reporter().screenshot(page, "sign-in failure")
        context.close()
        raise
    page.close()
    context.tracing.start(screenshots=True, snapshots=True)
    yield context
    context.close()


@pytest.fixture
def flow(request, signed_in_context: BrowserContext, settings: Settings, tmp_path) -> Iterator[ShoppingFlow]:
    reporter = Reporter()
    signed_in_context.tracing.start_chunk()
    page = signed_in_context.new_page()
    try:
        cart_page = CartPage(page, settings.base_url)
        with reporter.step("Empty the cart"):
            cart_page.empty()  # the account keeps its cart between runs
        yield ShoppingFlow(
            ItemCollector(SearchResultsPage(page, settings.base_url), reporter, settings.base_url),
            CartFiller(signed_in_context.new_page, reporter),
            CartVerifier(cart_page, reporter),
            reporter,
        )
    finally:
        if getattr(request.node, "call_failed", False):
            reporter.screenshot(page, "failure")
        trace = tmp_path / "trace.zip"
        signed_in_context.tracing.stop_chunk(path=trace)
        reporter.trace(trace)
        page.close()
