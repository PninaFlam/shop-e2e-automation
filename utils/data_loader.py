import json
from decimal import Decimal, InvalidOperation
from pathlib import Path

from models.search_scenario import SearchScenario


def load_scenarios(path: Path) -> list[SearchScenario]:
    """Load scenarios, naming the offending entry when the data is invalid."""
    entries = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(entries, list) or not entries:
        raise ValueError(f"{path.name}: expected a non-empty list of scenarios")
    scenarios = []
    for index, entry in enumerate(entries):
        try:
            scenarios.append(
                SearchScenario(
                    query=entry["query"],
                    max_price=Decimal(str(entry["max_price"])),
                    limit=entry.get("limit", 5),
                )
            )
        except (KeyError, TypeError, AttributeError, ValueError, InvalidOperation) as error:
            raise ValueError(f"{path.name}: scenario #{index} is invalid: {error!r}") from error
    return scenarios
