from dataclasses import dataclass
from decimal import Decimal


@dataclass(frozen=True)
class SearchScenario:
    query: str
    max_price: Decimal
    limit: int = 5

    def __post_init__(self) -> None:
        if not self.query.strip():
            raise ValueError("query must not be empty")
        if not self.max_price.is_finite() or self.max_price <= 0:
            raise ValueError("max_price must be a positive number")
        if type(self.limit) is not int or self.limit <= 0:
            raise ValueError("limit must be a positive integer")
