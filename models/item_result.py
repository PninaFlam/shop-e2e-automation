from dataclasses import dataclass


@dataclass(frozen=True)
class ItemResult:
    """What happened to one item while adding it to the cart."""

    url: str
    added: bool
    variants: tuple[str, ...] = ()
    error: str = ""
