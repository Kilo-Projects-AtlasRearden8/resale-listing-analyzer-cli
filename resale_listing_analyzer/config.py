"""Configuration for the resale listing analyzer."""

from __future__ import annotations

import json
import os
from dataclasses import dataclass
from pathlib import Path

DEFAULT_ENDPOINT = "http://localhost:11434/v1"
DEFAULT_MODEL = "llama3"
DEFAULT_TIMEOUT = 30.0
DEFAULT_TEMPERATURE = 0.3
CONFIG_FILE = Path.home() / ".resale-listing-analyzer" / "config.json"


@dataclass(frozen=True)
class Config:
    endpoint: str
    model: str
    timeout: float
    temperature: float


def load_config() -> Config:
    """Load configuration from config file, environment variables, and defaults."""
    data = {}
    if CONFIG_FILE.exists():
        try:
            data = json.loads(CONFIG_FILE.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            data = {}

    return Config(
        endpoint=str(data.get("endpoint", os.environ.get("RESELLER_ENDPOINT", DEFAULT_ENDPOINT))),
        model=str(data.get("model", os.environ.get("RESELLER_MODEL", DEFAULT_MODEL))),
        timeout=float(data.get("timeout", os.environ.get("RESELLER_TIMEOUT", DEFAULT_TIMEOUT))),
        temperature=float(
            data.get("temperature", os.environ.get("RESELLER_TEMPERATURE", DEFAULT_TEMPERATURE))
        ),
    )
