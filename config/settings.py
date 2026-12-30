import json
import os
from dataclasses import dataclass, field
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
SCENARIOS_FILE = ROOT / "data" / "search_scenarios.json"
PROFILES_FILE = ROOT / "config" / "profiles.json"
DEFAULT_PROFILE = "local"


@dataclass(frozen=True)
class Settings:
    email: str
    password: str = field(repr=False)  # keeps the password out of logs and tracebacks
    base_url: str
    locale: str
    headless: bool
    action_timeout_ms: int
    navigation_timeout_ms: int


def load_settings() -> Settings:
    """Credentials come from the environment or .env, everything else from the chosen profile."""
    load_dotenv(ROOT / ".env")
    values = {name: os.getenv(name, "") for name in ("SHOP_EMAIL", "SHOP_PASSWORD")}
    missing = [name for name, value in values.items() if not value.strip()]
    if missing:
        raise RuntimeError(f"Missing {', '.join(missing)}: copy .env.example to .env and fill it in")
    profile = _load_profile(os.getenv("TEST_PROFILE") or DEFAULT_PROFILE)
    return Settings(email=values["SHOP_EMAIL"], password=values["SHOP_PASSWORD"], **profile)


def _load_profile(name: str) -> dict:
    profiles = json.loads(PROFILES_FILE.read_text(encoding="utf-8"))
    if name not in profiles:
        raise RuntimeError(f"Unknown TEST_PROFILE '{name}'; available: {', '.join(profiles)}")
    return profiles[name]
