# Shop E2E automation

End-to-end test of a shopping scenario, built with Python, Playwright, pytest and Allure.

**Site under test:** [Demo Web Shop](https://demowebshop.tricentis.com/) by Tricentis, a public online shop made
for practising test automation.

The test:

1. Signs in.
2. Searches for items under a maximum price and collects up to `limit` links, moving to the next page if needed.
3. Opens each item, chooses its variants (size, color) at random and adds it to the cart.
4. Verifies that the cart sub-total does not exceed `max_price * number_of_items_found`.

## Setup

Requirements: Python 3.15, Google Chrome, and Allure 2 with Java for the report.

1. Install the packages:

   ```
   python -m pip install -r requirements.txt
   ```

2. [Register a test account](https://demowebshop.tricentis.com/register). Any made-up details will do.
3. Copy `.env.example` to `.env` and fill in the email and password of that account.

Use a dedicated account: its cart is emptied before every scenario.

## Run

```
python -m pytest --alluredir=allure-results
allure serve allure-results
```

The test runs in a visible Chrome window. The report contains the steps, a screenshot of every item and of the
cart, and a Playwright trace. The trace starts after sign-in, so it does not contain the password.

Scenarios are data-driven. To add one, edit `data/search_scenarios.json`:

```json
{ "query": "shoe", "max_price": "220", "limit": 5 }
```

## The four functions

All are in `flows/shopping_flow.py`:

| Function | What it does |
|---|---|
| `login` | Signs in and verifies that the account is shown in the top bar |
| `search_items_by_name_under_price` | Returns up to `limit` item URLs; fewer, or none, is a valid result |
| `add_items_to_cart` | Adds each item in its own tab, then returns to the search tab |
| `assert_cart_total_not_exceeds` | Compares the cart sub-total with the threshold |

## Architecture

Page Object Model, with dependencies in one direction: `tests` -> `flows` -> `pages`.

| Folder / file | Responsibility |
|---|---|
| `tests/` | The scenario only |
| `flows/` | Business logic. `ShoppingFlow` delegates to `ItemCollector`, `CartFiller` and `CartVerifier` |
| `pages/` | Locators and page actions |
| `models/` | Plain data objects |
| `utils/` | Price parsing, scenario loading, Allure reporting |
| `config/` | URL, locale and timeouts |
| `conftest.py` | Fixtures: one sign-in per run, empty cart before each scenario, trace per test |

## Behavior to know about

- The shop's catalog is small and part of it is out of stock. An item that cannot be added is reported as a
  warning with a screenshot, and the test continues. It fails if none of the items found could be added.
- The threshold uses the number of items found, as the exercise defines, even if some could not be added.
- The search also matches product descriptions, because few product names share a word.
- A variant can cost more than the listed price. The price is checked on the results page, and the cart
  sub-total includes the extra cost.
- Quantity stays 1, because the threshold is calculated per item.
- The random seed of the variants is written to the report.

## AI code review

The review of the AI-generated code is in [ReadMeAIBugs.md](ReadMeAIBugs.md).
