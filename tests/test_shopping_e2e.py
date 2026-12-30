import pytest

from config.settings import SCENARIOS_FILE
from flows.shopping_flow import ShoppingFlow
from models.search_scenario import SearchScenario
from utils.data_loader import load_scenarios


@pytest.mark.parametrize("scenario", load_scenarios(SCENARIOS_FILE), ids=lambda s: s.query)
def test_search_add_to_cart_and_verify_total(flow: ShoppingFlow, scenario: SearchScenario) -> None:
    urls = flow.search_items_by_name_under_price(scenario.query, scenario.max_price, scenario.limit)
    flow.add_items_to_cart(urls)
    flow.assert_cart_total_not_exceeds(scenario.max_price, len(urls))
