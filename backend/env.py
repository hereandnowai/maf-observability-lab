"""Reads settings out of the .env file. Kept tiny so every other file can import it."""

import os

from dotenv import load_dotenv

load_dotenv()  # loads .env once, no matter how many files import this module


def get(name: str, default: str = "") -> str:
    """Return an environment variable, or the default when it is missing or blank."""
    return os.environ.get(name, "").strip() or default


def need(name: str) -> str:
    """Return an environment variable, or stop with a message naming the missing one."""
    value = get(name)
    if not value:
        raise SystemExit(f"Missing {name}. Copy .env.example to .env and fill in {name}.")
    return value
