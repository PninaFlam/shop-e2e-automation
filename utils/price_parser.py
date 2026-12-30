import re
from decimal import Decimal

_PRICE = re.compile(r"(?:From )?(?P<amount>\d{1,3}(?:,\d{3})+\.\d{2}|\d+\.\d{2})")


def parse_price(text: str) -> Decimal:
    """Return the price in the text. Unknown formats raise instead of being guessed."""
    match = _PRICE.fullmatch(text.strip())
    if not match:
        raise ValueError(f"No supported price in {text!r}")
    return Decimal(match["amount"].replace(",", ""))
