import os
from dataclasses import dataclass, field
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
SCENARIOS_FILE = ROOT / "data" / "search_scenarios.json"


@dataclass(frozen=True)
class Settings:
    email: str
    password: str = field(repr=False)  # keeps the password out of logs and tracebacks
    base_url: str = "https://demowebshop.tricentis.com/"
    locale: str = "en-US"
    action_timeout_ms: int = 15_000
    navigation_timeout_ms: int = 45_000


def load_settings() -> Settings:
    load_dotenv(ROOT / ".env")
    values = {name: os.getenv(name, "") for name in ("SHOP_EMAIL", "SHOP_PASSWORD")}
    missing = [name for name, value in values.items() if not value.strip()]
    if missing:
        raise RuntimeError(f"Missing {', '.join(missing)}: copy .env.example to .env and fill it in")
    return Settings(email=values["SHOP_EMAIL"], password=values["SHOP_PASSWORD"])
