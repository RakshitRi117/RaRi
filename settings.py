"""Project-relative paths and lazy live-mode configuration."""

import os
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def load_settings():
    from dotenv import load_dotenv

    load_dotenv(ROOT / ".env")


def path_for(key, default):
    return ROOT / Path(os.getenv(key) or default).expanduser()


def required(key):
    value = os.getenv(key, "").strip()
    if not value:
        raise ValueError(f"Set {key} in .env for live mode.")
    return value


@lru_cache(maxsize=1)
def get_client():
    from openai import OpenAI

    return OpenAI(
        base_url=os.getenv("BASE_URL") or None,
        api_key=required("API_KEY"),
        timeout=45.0,
    )
